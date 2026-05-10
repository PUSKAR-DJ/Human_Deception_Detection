import numpy as np
import webrtcvad
import opensmile
import time
import logging
from collections import deque
from .models import VoiceAnalysisResult
from datetime import datetime

class AudioProcessor:
    def __init__(self, sample_rate=16000, frame_duration_ms=30):
        self.sample_rate = sample_rate
        self.frame_duration_ms = frame_duration_ms
        self.frame_size = int(sample_rate * frame_duration_ms / 1000)
        
        self.vad = webrtcvad.Vad(2) # Aggressiveness 0-3 (2 is moderate)
        
        # Audio buffer for OpenSMILE (processing window)
        # We need a large enough window to get meaningful features (e.g., 2 seconds)
        self.window_duration = 2.0 
        self.window_size = int(sample_rate * self.window_duration)
        self.audio_buffer = deque(maxlen=self.window_size)
        
        # VAD buffer
        self.vad_buffer = bytearray()
        self.frame_bytes = self.frame_size * 2 # 16-bit = 2 bytes per sample

        # Feature extractors
        try:
            self.smile = opensmile.Smile(
                feature_set=opensmile.FeatureSet.eGeMAPSv02,
                feature_level=opensmile.FeatureLevel.Functionals,
            )
            self.smile_active = True
        except Exception as e:
            logging.error(f"Failed to load OpenSMILE: {e}")
            self.smile_active = False

        # State for derived metrics
        self.speech_frames = 0
        self.total_frames = 0
        self.pause_frames = 0
        
        # Baseline / normalization (simple rolling history)
        self.pitch_history = deque(maxlen=20)
        self.energy_history = deque(maxlen=20)

    def process_chunk(self, pcm_data: bytes) -> bool:
        """
        Process a chunk of raw PCM audio (16-bit mono).
        Returns True if any speech is detected in this chunk.
        """
        # 1. Add to OpenSMILE buffer (float32)
        audio_chunk = np.frombuffer(pcm_data, dtype=np.int16)
        normalized_chunk = audio_chunk.astype(np.float32) / 32768.0
        self.audio_buffer.extend(normalized_chunk)
        
        # 2. Add to VAD buffer (bytes) and process 30ms frames
        self.vad_buffer.extend(pcm_data)
        
        chunk_has_speech = False
        
        while len(self.vad_buffer) >= self.frame_bytes:
            frame = self.vad_buffer[:self.frame_bytes]
            self.vad_buffer = self.vad_buffer[self.frame_bytes:]
            
            is_speech = False
            try:
                # Webrtcvad requires exactly 10/20/30ms 16bit PCM
                is_speech = self.vad.is_speech(bytes(frame), self.sample_rate)
            except Exception as e:
                logging.error(f"VAD Error: {e}")
            
            self.total_frames += 1
            if is_speech:
                self.speech_frames += 1
                self.pause_frames = 0
                chunk_has_speech = True
            else:
                self.pause_frames += 1
                
        return chunk_has_speech

    def analyze(self) -> VoiceAnalysisResult:
        """
        Perform analysis on the current buffer and return result.
        """
        if not self.smile_active or len(self.audio_buffer) < self.sample_rate: # Require at least 1 sec
            # Return empty/default result if not enough data
            return VoiceAnalysisResult(
                timestamp=datetime.utcnow().isoformat(),
                pause_duration=0.0,
                speech_rate=0.0,
                pitch_variance=0.0,
                loudness=0.0,
                is_speaking=False
            )
            
        signal = np.array(self.audio_buffer)
        
        # Extract features
        try:
            features = self.smile.process_signal(signal, self.sample_rate)
            
            # Extract key metrics from eGeMAPS
            # F0semitoneFrom27.5Hz_sma3nz_stddevNorm is a standard pitch variability metric in eGeMAPS
            # Loudness_sma3_mean is energy/loudness
            
            # Check availability of columns
            # We use iloc[0] because process_signal returns one row for Functionals level
            
            pitch_col = 'F0semitoneFrom27.5Hz_sma3nz_stddevNorm'
            loudness_col = 'Loudness_sma3_mean'
            
            pitch_var = 0.0
            loudness = 0.0
            
            if pitch_col in features.columns:
                pitch_var = float(features[pitch_col].iloc[0])
            
            if loudness_col in features.columns:
                loudness = float(features[loudness_col].iloc[0])
            
            if np.isnan(pitch_var): pitch_var = 0.0
            if np.isnan(loudness): loudness = 0.0
            
            self.pitch_history.append(pitch_var)
            self.energy_history.append(loudness)
            
            # Derived metrics moved to client side
            # stress_score and confidence_score removed

            
            # Speech rate proxy: not directly in eGeMAPS functionally without syllabification
            speech_rate = (self.speech_frames / max(1, self.total_frames)) * 5.0 # Arbitrary scale
            
            # Pause duration (current silence run)
            pause_duration = (self.pause_frames * self.frame_duration_ms) / 1000.0
            
            return VoiceAnalysisResult(
                timestamp=datetime.utcnow().isoformat(),
                pause_duration=round(pause_duration, 2),
                speech_rate=round(speech_rate, 2),
                pitch_variance=round(pitch_var, 2),
                loudness=round(loudness, 2),
                is_speaking=(self.pause_frames < 5)
            )

        except Exception as e:
            import traceback
            logging.error(f"Analysis Failed: {e}")
            logging.error(traceback.format_exc())
            return VoiceAnalysisResult(
                timestamp=datetime.utcnow().isoformat(),
                pause_duration=0.0,
                speech_rate=0.0,
                pitch_variance=0.0,
                loudness=0.0
            )

