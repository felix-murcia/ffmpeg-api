This file is a merged representation of the entire codebase, combined into a single document by Repomix.
The content has been processed where security check has been disabled.

# File Summary

## Purpose
This file contains a packed representation of the entire repository's contents.
It is designed to be easily consumable by AI systems for analysis, code review,
or other automated processes.

## File Format
The content is organized as follows:
1. This summary section
2. Repository information
3. Directory structure
4. Repository files (if enabled)
5. Multiple file entries, each consisting of:
  a. A header with the file path (## File: path/to/file)
  b. The full contents of the file in a code block

## Usage Guidelines
- This file should be treated as read-only. Any changes should be made to the
  original repository files, not this packed version.
- When processing this file, use the file path to distinguish
  between different files in the repository.
- Be aware that this file may contain sensitive information. Handle it with
  the same level of security as you would the original repository.

## Notes
- Some files may have been excluded based on .gitignore rules and Repomix's configuration
- Binary files are not included in this packed representation. Please refer to the Repository Structure section for a complete list of file paths, including binary files
- Files matching patterns in .gitignore are excluded
- Files matching default ignore patterns are excluded
- Security check has been disabled - content may contain sensitive information
- Files are sorted by Git change count (files with more changes are at the bottom)

# Directory Structure
```
src/
  modules/
    audio_helper/
      __init__.py
      audio_cleaner.py
      audio_converter.py
      audio_info_service.py
      audio_stream_detector.py
      audio_validator.py
      base.py
      exceptions.py
      ffmpeg_executor.py
      file_handler.py
    video_helper/
      __init__.py
      base.py
      exceptions.py
      ffmpeg_executor.py
      file_handler.py
      video_creator.py
      video_optimizer.py
    __init__.py
    audio_routes.py
    config.py
    ffmpeg_runner.py
    gpu.py
    process_manager.py
    utils.py
    video_routes.py
tests/
  __init__.py
  conftest.py
  test_audio_helper.py
  test_audio_routes.py
.gitignore
app.py
docker-compose.yml
Dockerfile
README.md
requirements.txt
```

# Files

## File: src/modules/audio_helper/__init__.py
````python
"""
Audio helper modules - SOLID refactored audio processing services.
"""

from .file_handler import FileHandler
from .ffmpeg_executor import FFmpegExecutor
from .audio_info_service import AudioInfoService
from .audio_converter import AudioConverter
from .audio_cleaner import AudioCleaner
from .audio_validator import AudioValidator
from .audio_stream_detector import AudioStreamDetector
from .exceptions import (
    AudioProcessingError,
    AudioValidationError,
    AudioConversionError,
    AudioInfoError,
    AudioCleanError,
    FileNotFoundError,
)

__all__ = [
    "FileHandler",
    "FFmpegExecutor",
    "AudioInfoService",
    "AudioConverter",
    "AudioCleaner",
    "AudioValidator",
    "AudioStreamDetector",
    "AudioProcessingError",
    "AudioValidationError",
    "AudioConversionError",
    "AudioInfoError",
    "AudioCleanError",
    "FileNotFoundError",
]
````

## File: src/modules/audio_helper/audio_cleaner.py
````python
"""
Audio cleaner service - normalizes and standardizes audio.
"""

import os
import subprocess
from typing import Optional, Tuple
from .base import AudioService
from .exceptions import AudioCleanError
from .ffmpeg_executor import FFmpegExecutor
from .file_handler import FileHandler


class AudioCleaner(AudioService):
    """Service for cleaning and normalizing audio files."""

    # Output format
    OUTPUT_FORMAT = "wav"
    MIME_TYPE = "audio/wav"
    DEFAULT_FILENAME = "cleaned.wav"
    ORIGINAL_FILENAME = "original.wav"

    # FFmpeg parameters for cleaning (WAV 16kHz mono, max speed)
    CLEAN_PARAMS = ["-ac", "1", "-ar", "16000", "-acodec", "pcm_s16le"]

    def __init__(
        self,
        ffmpeg_executor: FFmpegExecutor,
        file_handler: FileHandler,
        logger,
        timeout: int = 60,
    ):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler
        self.logger = logger
        self.timeout = timeout

    def clean(self, input_path: str, temp_id: str) -> Tuple[bytes, str, str]:
        """
        Clean audio file - convert to standard format (16kHz mono WAV).

        On failure, returns original audio as fallback.

        Args:
            input_path: Path to input audio file
            temp_id: Temporary ID for output file

        Returns:
            Tuple of (audio_bytes, mime_type, filename)

        Raises:
            AudioCleanError: If cleaning fails catastrophically
        """
        output_path = self.file_handler.generate_temp_path(
            temp_id, f".{self.OUTPUT_FORMAT}"
        )

        self.logger.info(f"[CLEAN] Processing: {input_path}")
        self.logger.info(
            f"[CLEAN] Original size: {self.file_handler.get_size(input_path)} bytes"
        )

        # Build command with threading for speed
        cmd = (
            ["ffmpeg", "-threads", "0", "-i", input_path]
            + self.CLEAN_PARAMS
            + ["-y", output_path]
        )

        self.logger.info(f"[CLEAN] Command: {' '.join(cmd)}")

        try:
            result = self.ffmpeg_executor.run_ffmpeg(cmd, timeout=self.timeout)

            if result[0] != 0:  # non-zero exit code
                self.logger.error(f"[CLEAN] FFmpeg error: {result[2]}")
                return self._return_original(input_path)

        except subprocess.TimeoutExpired:
            self.logger.error("[CLEAN] Timeout after 60 seconds")
            return self._return_original(input_path)
        except Exception as e:
            self.logger.error(f"[CLEAN] Error: {e}")
            return self._return_original(input_path)

        # Check if output was created
        if not self.file_handler.exists(output_path):
            self.logger.error("[CLEAN] Output file not created")
            return self._return_original(input_path)

        # Read cleaned audio
        try:
            with open(output_path, "rb") as f:
                data = f.read()
        except Exception as e:
            self.logger.error(f"[CLEAN] Failed to read output: {e}")
            return self._return_original(input_path)
        finally:
            self.file_handler.cleanup(output_path)

        self.logger.info(f"[CLEAN] Output size: {len(data)} bytes")

        return data, self.MIME_TYPE, self.DEFAULT_FILENAME

    def _return_original(self, input_path: str) -> Tuple[bytes, str, str]:
        """Return original audio as fallback."""
        try:
            with open(input_path, "rb") as f:
                data = f.read()
            return data, self.MIME_TYPE, self.ORIGINAL_FILENAME
        except Exception as e:
            self.logger.error(f"[CLEAN] Failed to read original: {e}")
            raise AudioCleanError("Failed to read original file") from e

    def process(self, input_path: str, temp_id: str) -> Tuple[bytes, str, str]:
        """Alias for clean to satisfy AudioService interface."""
        return self.clean(input_path, temp_id)
````

## File: src/modules/audio_helper/audio_converter.py
````python
"""
Audio converter service - converts audio to different formats.
"""

import os
import subprocess
from typing import Optional, Tuple
from .base import AudioService
from .exceptions import AudioConversionError
from .ffmpeg_executor import FFmpegExecutor
from .file_handler import FileHandler


class AudioConverter(AudioService):
    """Service for converting audio files to different formats."""

    # Supported formats
    FORMAT_WAV = "wav"
    FORMAT_MP3 = "mp3"

    SUPPORTED_FORMATS = [FORMAT_WAV, FORMAT_MP3]

    # FFmpeg configurations per format
    FORMAT_CONFIGS = {
        FORMAT_WAV: {
            "args": [
                "-ac",
                "1",
                "-ar",
                "16000",
                "-acodec",
                "pcm_s16le",
                "-f",
                "wav",
                "-threads",
                "0",
            ],
            "mime_type": "audio/wav",
        },
        FORMAT_MP3: {
            "args": [
                "-vn",
                "-acodec",
                "libmp3lame",
                "-q:a",
                "9",
                "-threads",
                "0",
            ],  # VBR mínimo, tamaño reducido
            "mime_type": "audio/mpeg",
        },
    }

    def __init__(self, ffmpeg_executor: FFmpegExecutor, file_handler: FileHandler):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler

    def convert(
        self, input_path: str, output_format: str, temp_id: str
    ) -> Tuple[bytes, str, str]:
        """
        Convert audio file to specified format.

        Args:
            input_path: Path to input audio file
            output_format: Target format (wav or mp3)
            temp_id: Temporary ID for output file

        Returns:
            Tuple of (audio_bytes, mime_type, filename)

        Raises:
            AudioConversionError: If conversion fails or format unsupported
        """
        if output_format not in self.SUPPORTED_FORMATS:
            raise AudioConversionError(
                f"Unsupported format: {output_format}. "
                f"Supported: {self.SUPPORTED_FORMATS}"
            )

        config = self.FORMAT_CONFIGS[output_format]
        output_path = self.file_handler.generate_temp_path(temp_id, f".{output_format}")

        # Build command with threading for speed
        cmd = (
            ["ffmpeg", "-threads", "0", "-i", input_path]
            + config["args"]
            + ["-y", output_path]
        )

        try:
            self.ffmpeg_executor.run_ffmpeg(cmd)
        except subprocess.CalledProcessError as e:
            raise AudioConversionError(f"FFmpeg conversion failed: {e.stderr}") from e
        except Exception as e:
            raise AudioConversionError(f"Conversion error: {str(e)}") from e

        # Read output file
        try:
            with open(output_path, "rb") as f:
                audio_data = f.read()
        except Exception as e:
            raise AudioConversionError(f"Failed to read output file: {str(e)}") from e
        finally:
            # Cleanup
            self.file_handler.cleanup(output_path)

        mime_type = config["mime_type"]
        filename = f"converted.{output_format}"

        return audio_data, mime_type, filename

    def process(
        self, input_path: str, output_format: str, temp_id: str
    ) -> Tuple[bytes, str, str]:
        """Alias for convert to satisfy AudioService interface."""
        return self.convert(input_path, output_format, temp_id)

    def get_conversion_command(
        self, input_file: str, output_file: str, fmt: str
    ) -> list:
        """Get ffmpeg command for conversion (for suggested_conversion)."""
        if fmt not in self.FORMAT_CONFIGS:
            raise AudioConversionError(f"Unsupported format: {fmt}")
        config = self.FORMAT_CONFIGS[fmt]
        return ["ffmpeg", "-i", input_file] + config["args"] + ["-y", output_file]

    def convert_to_wav16k_mono(
        self, input_path: str, temp_id: str
    ) -> Tuple[bytes, str, str]:
        """
        Convert any audio to 16kHz mono WAV (standard format for transcription).

        This is a convenience method that always targets WAV with these ffmpeg args:
        -ac 1 (mono) -ar 16000 (16kHz) -f wav

        Args:
            input_path: Path to input audio file
            temp_id: Temporary ID for output file

        Returns:
            Tuple of (audio_bytes, mime_type="audio/wav", filename="converted.wav")

        Raises:
            AudioConversionError: If conversion fails
        """
        return self.convert(input_path, self.FORMAT_WAV, temp_id)

    def convert_to_mp3_file(
        self, input_path: str, delete_original: bool = False
    ) -> str:
        """
        Convert audio file to MP3 and optionally delete original.

        This replicates the ffmpeg command used in legacy client code:
        ffmpeg -i input -acodec libmp3lame -ab 192k -y output.mp3

        Args:
            input_path: Path to input audio file
            delete_original: If True, remove input file after successful conversion

        Returns:
            Path to the output MP3 file

        Raises:
            AudioConversionError: If conversion fails
        """
        if not self.file_handler.exists(input_path):
            raise AudioConversionError(f"Input file not found: {input_path}")

        output_path = os.path.splitext(input_path)[0] + ".mp3"

        # Build command matching legacy client but optimized for size & speed
        cmd = [
            "ffmpeg",
            "-threads",
            "0",
            "-i",
            input_path,
            "-vn",
            "-acodec",
            "libmp3lame",
            "-q:a",
            "9",  # VBR lowest quality for minimal size
            "-y",
            output_path,
        ]

        try:
            self.ffmpeg_executor.run_ffmpeg(cmd, check=True)
        except subprocess.CalledProcessError as e:
            raise AudioConversionError(
                f"FFmpeg MP3 conversion failed: {e.stderr}"
            ) from e
        except Exception as e:
            raise AudioConversionError(f"MP3 conversion error: {str(e)}") from e

        if not self.file_handler.exists(output_path):
            raise AudioConversionError("MP3 output file was not created")

        # Optionally delete original
        if delete_original:
            try:
                self.file_handler.cleanup(input_path)
            except Exception as e:
                # Log but don't fail if original cannot be deleted
                import warnings

                warnings.warn(f"Failed to delete original file {input_path}: {e}")

        return output_path
````

## File: src/modules/audio_helper/audio_info_service.py
````python
"""
Audio info service - extracts metadata from audio files.
"""

import json
from typing import Dict, Any, Optional, Tuple
from .base import AudioService
from .exceptions import AudioInfoError
from .ffmpeg_executor import FFmpegExecutor
from .file_handler import FileHandler


class AudioInfoService(AudioService):
    """Service for extracting audio metadata using FFprobe."""

    def __init__(self, ffmpeg_executor: FFmpegExecutor, file_handler: FileHandler):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler

    def get_audio_info(self, file_path: str) -> Dict[str, Any]:
        """
        Extract audio metadata from file.

        Args:
            file_path: Path to audio file

        Returns:
            Dictionary with audio metadata (duration, codec, sample_rate, channels)

        Raises:
            AudioInfoError: If ffprobe fails or file is invalid
        """
        if not self.file_handler.exists(file_path):
            raise AudioInfoError(f"File not found: {file_path}")

        cmd = [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            file_path,
        ]

        try:
            _, stdout, _ = self.ffmpeg_executor.run_ffprobe(cmd)
            info = json.loads(stdout)
        except Exception as e:
            raise AudioInfoError(f"FFprobe error: {str(e)}") from e

        # Extract audio stream
        audio_stream = next(
            (s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None
        )

        duration = float(info.get("format", {}).get("duration", 0))

        result = {
            "duration": duration,
            "codec": audio_stream.get("codec_name") if audio_stream else None,
            "sample_rate": audio_stream.get("sample_rate") if audio_stream else None,
            "channels": audio_stream.get("channels") if audio_stream else None,
        }

        return result

    def process(self, file_path: str) -> Dict[str, Any]:
        """Alias for get_audio_info to satisfy AudioService interface."""
        return self.get_audio_info(file_path)
````

## File: src/modules/audio_helper/audio_stream_detector.py
````python
"""
Audio stream detector - checks if a video/audio file contains an audio stream.
"""

import os
from typing import Optional
from .ffmpeg_executor import FFmpegExecutor


class AudioStreamDetector:
    """Detects if a media file contains an audio stream."""

    def __init__(self, ffmpeg_executor: FFmpegExecutor):
        self.ffmpeg_executor = ffmpeg_executor

    def has_audio_stream(self, file_path: str, timeout: int = 10) -> bool:
        """
        Check if a video/audio file contains an audio stream.

        Replicates the ffprobe command:
        ffprobe -v error -select_streams a:0 -show_entries stream=codec_type -of csv=p=0 file_path

        Args:
            file_path: Path to media file
            timeout: Timeout in seconds for ffprobe command

        Returns:
            True if audio stream exists, False otherwise
        """
        if not os.path.exists(file_path):
            return False

        cmd = [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=codec_type",
            "-of",
            "csv=p=0",
            file_path,
        ]

        try:
            _, stdout, stderr = self.ffmpeg_executor.run_ffprobe(cmd)
            return bool(stdout.strip())
        except Exception:
            # Fallback: check if file has reasonable size (> 10KB)
            try:
                return os.path.getsize(file_path) > 10240
            except Exception:
                return False
````

## File: src/modules/audio_helper/audio_validator.py
````python
"""
Audio validator service - validates audio files for transcription suitability.
"""

import json
import re
from typing import Dict, Any, Optional, Tuple
from .base import AudioService
from .exceptions import AudioValidationError
from .ffmpeg_executor import FFmpegExecutor
from .file_handler import FileHandler


class AudioValidator(AudioService):
    """Service for validating audio files for transcription."""

    # Thresholds
    MIN_DURATION = 1.0  # seconds
    MAX_DURATION_ISSUE = 7200.0  # 2 hours - hard limit
    MAX_DURATION_WARNING = 3600.0  # 1 hour - warning
    MIN_SAMPLE_RATE = 8000  # Hz
    RECOMMENDED_SAMPLE_RATE = 16000  # Hz
    MIN_BITRATE = 32000  # bps
    SILENCE_THRESHOLD = 0.5  # 50% silence is an issue
    SILENCE_WARNING_THRESHOLD = 0.3  # 30% silence is a warning
    VOICE_DETECTION_THRESHOLD = 0.9  # 90% silence means no voice
    VOLUME_ISSUE_THRESHOLD = -30.0  # dB
    VOLUME_WARNING_LOWER = -20.0  # dB
    VOLUME_WARNING_UPPER = -5.0  # dB

    # Recommended codecs
    RECOMMENDED_CODECS = ["mp3", "wav", "opus", "aac", "flac"]

    def __init__(
        self,
        ffmpeg_executor: FFmpegExecutor,
        file_handler: FileHandler,
        format_duration_func,
    ):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler
        self.format_duration = format_duration_func

    def validate(self, file_path: str) -> Dict[str, Any]:
        """
        Validate audio file for transcription suitability.

        Args:
            file_path: Path to audio file

        Returns:
            Validation result dictionary with keys:
                - valid: bool
                - optimal: bool
                - issues: list[str]
                - warnings: list[str]
                - recommendations: list[str]
                - metadata: dict
                - suggested_conversion: dict
        """
        if not self.file_handler.exists(file_path):
            raise AudioValidationError(f"File not found: {file_path}")

        # 1. Get basic info via ffprobe
        try:
            audio_stream, duration, codec, sample_rate, channels, bitrate = (
                self._probe_audio(file_path)
            )
        except Exception as e:
            raise AudioValidationError(f"FFprobe failed: {str(e)}") from e

        if not audio_stream:
            return {
                "valid": False,
                "optimal": False,
                "issues": ["No se encontró stream de audio en el archivo"],
                "warnings": [],
                "recommendations": [],
                "metadata": {},
                "suggested_conversion": None,
            }

        # 2. Basic validations
        issues, warnings, recommendations = self._validate_basic(
            duration, codec, sample_rate, channels, bitrate
        )

        # 3. Quality analysis (volume, silence)
        mean_volume, max_volume, silence_duration = self._analyze_quality(
            file_path, duration
        )

        # 4. Volume checks
        self._check_volume(mean_volume, issues, warnings)

        # 5. Silence checks
        self._check_silence(silence_duration, duration, issues, warnings)

        # 6. Voice detection
        has_voice = self._detect_voice(silence_duration, duration, issues)

        # 7. Format recommendations
        self._check_codec(codec, recommendations)
        self._check_sample_rate(sample_rate, recommendations)
        self._check_channels(channels, recommendations)

        # 8. Final validity
        is_valid = len(issues) == 0
        is_optimal = is_valid and len(warnings) == 0

        # Build metadata
        metadata = self._build_metadata(
            duration,
            codec,
            sample_rate,
            channels,
            bitrate,
            mean_volume,
            max_volume,
            silence_duration,
            has_voice,
        )

        # Build suggested conversion
        suggested_conversion = self._build_suggestion(is_optimal)

        return {
            "valid": is_valid,
            "optimal": is_optimal,
            "issues": issues,
            "warnings": warnings,
            "recommendations": recommendations,
            "metadata": metadata,
            "suggested_conversion": suggested_conversion,
        }

    def _probe_audio(
        self, file_path: str
    ) -> Tuple[Optional[Dict], float, str, int, int, int]:
        """Probe audio file with ffprobe."""
        cmd = [
            "ffprobe",
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            file_path,
        ]

        _, stdout, _ = self.ffmpeg_executor.run_ffprobe(cmd)
        info = json.loads(stdout)

        # Find audio stream
        audio_stream = None
        for stream in info.get("streams", []):
            if stream.get("codec_type") == "audio":
                audio_stream = stream
                break

        duration = float(info.get("format", {}).get("duration", 0))
        codec = audio_stream.get("codec_name", "unknown") if audio_stream else "unknown"
        sample_rate = int(audio_stream.get("sample_rate", 0)) if audio_stream else 0
        channels = int(audio_stream.get("channels", 0)) if audio_stream else 0
        bitrate = (
            int(audio_stream.get("bit_rate", 0))
            if audio_stream and audio_stream.get("bit_rate")
            else 0
        )

        return audio_stream, duration, codec, sample_rate, channels, bitrate

    def _validate_basic(
        self, duration: float, codec: str, sample_rate: int, channels: int, bitrate: int
    ) -> Tuple[list, list, list]:
        """Perform basic validations."""
        issues = []
        warnings = []
        recommendations = []

        # Duration
        if duration < self.MIN_DURATION:
            issues.append(
                f"El audio es demasiado corto (menos de {self.MIN_DURATION} segundo)"
            )
        elif duration > self.MAX_DURATION_ISSUE:
            issues.append(
                f"El audio es demasiado largo (> {self.MAX_DURATION_ISSUE / 3600:.0f} horas) para transcripción"
            )
        elif duration > self.MAX_DURATION_WARNING:
            warnings.append(
                f"El audio es muy largo (> {self.MAX_DURATION_WARNING / 3600:.0f} horas), puede tardar mucho en transcribirse"
            )

        # Sample rate
        if sample_rate < self.MIN_SAMPLE_RATE:
            issues.append(
                f"Frecuencia de muestreo demasiado baja ({sample_rate} Hz). Mínimo {self.MIN_SAMPLE_RATE} Hz"
            )
        elif sample_rate < self.RECOMMENDED_SAMPLE_RATE:
            warnings.append(
                f"Frecuencia de muestreo baja ({sample_rate} Hz). Se recomienda {self.RECOMMENDED_SAMPLE_RATE} Hz o más"
            )

        # Channels
        if channels == 0:
            issues.append("No se detectaron canales de audio")
        elif channels > 2:
            warnings.append(
                f"Audio con {channels} canales. Se convertirá a mono para transcripción"
            )

        # Bitrate
        if bitrate > 0 and bitrate < self.MIN_BITRATE:
            warnings.append(
                f"Bitrate bajo ({bitrate // 1000} kbps). La calidad podría ser insuficiente"
            )

        return issues, warnings, recommendations

    def _analyze_quality(
        self, file_path: str, duration: float
    ) -> Tuple[Optional[float], Optional[float], float]:
        """Analyze audio quality with ffmpeg filters."""
        cmd = [
            "ffmpeg",
            "-threads",
            "0",
            "-i",
            file_path,
            "-af",
            "volumedetect,silencedetect=noise=-30dB:d=0.5",
            "-f",
            "null",
            "-",
        ]

        try:
            result = self.ffmpeg_executor.run_ffmpeg(cmd, timeout=30)
            stderr = result[2]
        except Exception:
            # If quality analysis fails, return None values
            return None, None, 0.0

        mean_volume = None
        max_volume = None
        silence_duration = 0.0

        for line in stderr.split("\n"):
            if "mean_volume" in line:
                match = re.search(r"mean_volume:\s*(-?\d+\.?\d*)\s*dB", line)
                if match:
                    mean_volume = float(match.group(1))
            elif "max_volume" in line:
                match = re.search(r"max_volume:\s*(-?\d+\.?\d*)\s*dB", line)
                if match:
                    max_volume = float(match.group(1))
            elif "silence_start" in line:
                match = re.search(r"silence_duration:\s*(\d+\.?\d*)", line)
                if match:
                    silence_duration += float(match.group(1))

        return mean_volume, max_volume, silence_duration

    def _check_volume(self, mean_volume: Optional[float], issues: list, warnings: list):
        """Check volume levels."""
        if mean_volume is None:
            return

        if mean_volume < self.VOLUME_ISSUE_THRESHOLD:
            issues.append(
                f"Volumen muy bajo ({mean_volume:.1f} dB). El audio apenas se escucha"
            )
        elif mean_volume < self.VOLUME_WARNING_LOWER:
            warnings.append(
                f"Volumen bajo ({mean_volume:.1f} dB). Puede afectar la transcripción"
            )
        elif mean_volume > self.VOLUME_WARNING_UPPER:
            warnings.append(
                f"Volumen muy alto ({mean_volume:.1f} dB). Puede haber distorsión"
            )

    def _check_silence(
        self, silence_duration: float, duration: float, issues: list, warnings: list
    ):
        """Check silence ratio."""
        if duration <= 0:
            return

        silence_ratio = silence_duration / duration

        if silence_ratio > self.SILENCE_THRESHOLD:
            issues.append(
                f"Demasiado silencio en el audio ({silence_duration:.1f}s de {duration:.1f}s)"
            )
        elif silence_ratio > self.SILENCE_WARNING_THRESHOLD:
            warnings.append(
                f"Mucho silencio en el audio ({silence_duration:.1f}s de {duration:.1f}s)"
            )

    def _detect_voice(
        self, silence_duration: float, duration: float, issues: list
    ) -> bool:
        """Detect if audio likely contains voice."""
        if duration <= 0:
            return True

        silence_ratio = silence_duration / duration

        if silence_ratio > self.VOICE_DETECTION_THRESHOLD:
            issues.append("El audio parece no contener voz (demasiado silencio)")
            return False
        return True

    def _check_codec(self, codec: str, recommendations: list):
        """Check codec suitability."""
        if codec not in self.RECOMMENDED_CODECS:
            recommendations.append(
                f"El códec {codec} puede no ser óptimo. Se recomienda convertir a WAV o MP3"
            )

    def _check_sample_rate(self, sample_rate: int, recommendations: list):
        """Check sample rate."""
        if sample_rate != self.RECOMMENDED_SAMPLE_RATE:
            recommendations.append(
                "Se recomienda convertir a 16kHz para mejor rendimiento de transcripción"
            )

    def _check_channels(self, channels: int, recommendations: list):
        """Check channel count."""
        if channels != 1:
            recommendations.append("Se recomienda convertir a mono para transcripción")

    def _build_metadata(
        self,
        duration: float,
        codec: str,
        sample_rate: int,
        channels: int,
        bitrate: int,
        mean_volume: Optional[float],
        max_volume: Optional[float],
        silence_duration: float,
        has_voice: bool,
    ) -> Dict[str, Any]:
        """Build metadata dictionary."""
        return {
            "duration_seconds": duration,
            "duration_formatted": self.format_duration(duration),
            "codec": codec,
            "sample_rate_hz": sample_rate,
            "channels": channels,
            "bitrate_kbps": bitrate // 1000 if bitrate > 0 else None,
            "mean_volume_db": mean_volume,
            "max_volume_db": max_volume,
            "silence_duration_seconds": silence_duration,
            "silence_percentage": round((silence_duration / duration) * 100, 1)
            if duration > 0
            else 0,
            "has_voice": has_voice,
        }

    def _build_suggestion(self, is_optimal: bool) -> Optional[Dict[str, Any]]:
        """Build suggested conversion dict."""
        if is_optimal:
            return {"needs_conversion": False}
        return {
            "needs_conversion": True,
            "target_format": "wav",
            "target_sample_rate": 16000,
            "target_channels": 1,
            "command": "ffmpeg -i input.wav -ac 1 -ar 16000 output.wav",
        }

    def process(self, file_path: str) -> Dict[str, Any]:
        """Alias for validate to satisfy AudioService interface."""
        return self.validate(file_path)
````

## File: src/modules/audio_helper/base.py
````python
"""
Abstract base classes for audio processing.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple


class AudioService(ABC):
    """Abstract base class for all audio services."""

    @abstractmethod
    def process(self, *args, **kwargs):
        """Main processing method."""
        pass


class FileHandler(ABC):
    """Abstract base class for file handling operations."""

    @abstractmethod
    def save_upload(self, file_storage, temp_id: str) -> str:
        """Save uploaded file to temporary location."""
        pass

    @abstractmethod
    def cleanup(self, *file_paths: str):
        """Remove temporary files."""
        pass

    @abstractmethod
    def generate_temp_path(self, temp_id: str, suffix: str = "") -> str:
        """Generate a temporary file path."""
        pass


class FFmpegExecutor(ABC):
    """Abstract base class for FFmpeg/FFprobe execution."""

    @abstractmethod
    def run_ffmpeg(
        self, cmd: list, timeout: Optional[int] = None
    ) -> Tuple[int, str, str]:
        """Run ffmpeg command and return exit code, stdout, stderr."""
        pass

    @abstractmethod
    def run_ffprobe(
        self, cmd: list, timeout: Optional[int] = None
    ) -> Tuple[int, str, str]:
        """Run ffprobe command and return exit code, stdout, stderr."""
        pass
````

## File: src/modules/audio_helper/exceptions.py
````python
"""
Custom exceptions for audio processing.
"""


class AudioProcessingError(Exception):
    """Base exception for audio processing errors."""

    pass


class AudioValidationError(AudioProcessingError):
    """Raised when audio validation fails."""

    pass


class AudioConversionError(AudioProcessingError):
    """Raised when audio conversion fails."""

    pass


class AudioInfoError(AudioProcessingError):
    """Raised when retrieving audio info fails."""

    pass


class AudioCleanError(AudioProcessingError):
    """Raised when audio cleaning fails."""

    pass


class FileNotFoundError(AudioProcessingError):
    """Raised when a file is not found."""

    pass
````

## File: src/modules/audio_helper/ffmpeg_executor.py
````python
"""
FFmpeg/FFprobe executor abstraction.
"""

import subprocess
from typing import Tuple, Optional, List


class FFmpegExecutor:
    """Executes FFmpeg and FFprobe commands with consistent error handling."""

    def __init__(self, logger):
        self.logger = logger

    def run_ffmpeg(
        self, cmd: List[str], timeout: Optional[int] = None, check: bool = True
    ) -> Tuple[int, str, str]:
        """
        Run ffmpeg command.

        Returns:
            Tuple of (returncode, stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if check=True and command fails
            subprocess.TimeoutExpired: if timeout occurs
        """
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout, check=check
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            self.logger.error(f"FFmpeg error: {e.stderr}")
            raise
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"FFmpeg timeout after {timeout}s")
            raise
        except Exception as e:
            self.logger.error(f"FFmpeg unexpected error: {e}")
            raise

    def run_ffprobe(
        self, cmd: List[str], timeout: Optional[int] = None
    ) -> Tuple[int, str, str]:
        """
        Run ffprobe command.

        Returns:
            Tuple of (returncode, stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if command fails
            subprocess.TimeoutExpired: if timeout occurs
        """
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout, check=True
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            self.logger.error(f"FFprobe error: {e.stderr}")
            raise
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"FFprobe timeout after {timeout}s")
            raise
        except Exception as e:
            self.logger.error(f"FFprobe unexpected error: {e}")
            raise

    def run_ffmpeg_capture_output(self, cmd: List[str]) -> Tuple[str, str]:
        """
        Run ffmpeg and capture output (convenience method).

        Returns:
            Tuple of (stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if command fails
        """
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout, result.stderr
````

## File: src/modules/audio_helper/file_handler.py
````python
"""
File handler for temporary file management.
"""

import os
import uuid
import shutil
from typing import Optional


class FileHandler:
    """Handles temporary file operations for audio processing."""

    def __init__(self, temp_dir: str = "/tmp"):
        self.temp_dir = temp_dir

    def save_upload(self, file_storage, temp_id: str) -> str:
        """Save uploaded file to temporary location."""
        input_path = self.generate_temp_path(temp_id)
        file_storage.save(input_path)
        return input_path

    def save_upload_with_suffix(self, file_storage, temp_id: str, suffix: str) -> str:
        """Save uploaded file with specific suffix."""
        input_path = self.generate_temp_path(temp_id, suffix)
        file_storage.save(input_path)
        return input_path

    def copy_file(self, source_path: str, temp_id: str) -> str:
        """Copy a file to temporary location."""
        dest_path = self.generate_temp_path(temp_id, os.path.splitext(source_path)[1])
        shutil.copy2(source_path, dest_path)
        return dest_path

    def generate_temp_path(self, temp_id: str, suffix: str = "") -> str:
        """Generate a temporary file path."""
        return os.path.join(self.temp_dir, f"audio_{temp_id}{suffix}")

    def cleanup(self, *file_paths: str, raise_error: bool = False):
        """Remove temporary files."""
        for path in file_paths:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception as e:
                if raise_error:
                    raise e
                # Silently ignore cleanup errors

    def exists(self, path: str) -> bool:
        """Check if file exists."""
        return os.path.exists(path)

    def get_size(self, path: str) -> int:
        """Get file size in bytes."""
        return os.path.getsize(path)
````

## File: src/modules/video_helper/__init__.py
````python
"""
Video helper modules - SOLID refactored video processing services.
"""

from .file_handler import FileHandler
from .ffmpeg_executor import FFmpegExecutor
from .video_optimizer import VideoOptimizer
from .video_creator import VideoCreator
from .exceptions import (
    VideoProcessingError,
    VideoOptimizationError,
    VideoCreationError,
    VideoValidationError,
    VideoInfoError,
    FileNotFoundError,
)

__all__ = [
    "FileHandler",
    "FFmpegExecutor",
    "VideoOptimizer",
    "VideoCreator",
    "VideoProcessingError",
    "VideoOptimizationError",
    "VideoCreationError",
    "VideoValidationError",
    "VideoInfoError",
    "FileNotFoundError",
]
````

## File: src/modules/video_helper/base.py
````python
"""
Abstract base classes for video processing.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple


class VideoService(ABC):
    """Abstract base class for all video services."""

    @abstractmethod
    def process(self, *args, **kwargs):
        """Main processing method."""
        pass


class FileHandler(ABC):
    """Abstract base class for file handling operations."""

    @abstractmethod
    def save_upload(self, file_storage, temp_id: str) -> str:
        """Save uploaded file to temporary location."""
        pass

    @abstractmethod
    def cleanup(self, *file_paths: str):
        """Remove temporary files."""
        pass

    @abstractmethod
    def generate_temp_path(self, temp_id: str, suffix: str = "") -> str:
        """Generate a temporary file path."""
        pass

    @abstractmethod
    def copy_file(self, source_path: str, temp_id: str) -> str:
        """Copy a file to temporary location."""
        pass

    @abstractmethod
    def exists(self, path: str) -> bool:
        """Check if file exists."""
        pass

    @abstractmethod
    def get_size(self, path: str) -> int:
        """Get file size in bytes."""
        pass


class FFmpegExecutor(ABC):
    """Abstract base class for FFmpeg/FFprobe execution."""

    @abstractmethod
    def run_ffmpeg(
        self, cmd: list, timeout: Optional[int] = None, check: bool = True
    ) -> Tuple[int, str, str]:
        """Run ffmpeg command and return exit code, stdout, stderr."""
        pass

    @abstractmethod
    def run_ffprobe(
        self, cmd: list, timeout: Optional[int] = None
    ) -> Tuple[int, str, str]:
        """Run ffprobe command and return exit code, stdout, stderr."""
        pass
````

## File: src/modules/video_helper/exceptions.py
````python
"""
Custom exceptions for video processing.
"""


class VideoProcessingError(Exception):
    """Base exception for video processing errors."""

    pass


class VideoOptimizationError(VideoProcessingError):
    """Raised when video optimization fails."""

    pass


class VideoCreationError(VideoProcessingError):
    """Raised when video creation fails."""

    pass


class VideoValidationError(VideoProcessingError):
    """Raised when video validation fails."""

    pass


class VideoInfoError(VideoProcessingError):
    """Raised when retrieving video info fails."""

    pass


class FileNotFoundError(VideoProcessingError):
    """Raised when a file is not found."""

    pass
````

## File: src/modules/video_helper/ffmpeg_executor.py
````python
"""
FFmpeg/FFprobe executor abstraction (video).
"""

import subprocess
from typing import Tuple, Optional, List


class FFmpegExecutor:
    """Executes FFmpeg and FFprobe commands with consistent error handling."""

    def __init__(self, logger):
        self.logger = logger

    def run_ffmpeg(
        self, cmd: List[str], timeout: Optional[int] = None, check: bool = True
    ) -> Tuple[int, str, str]:
        """
        Run ffmpeg command.

        Returns:
            Tuple of (returncode, stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if check=True and command fails
            subprocess.TimeoutExpired: if timeout occurs
        """
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout, check=check
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            self.logger.error(f"FFmpeg error: {e.stderr}")
            raise
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"FFmpeg timeout after {timeout}s")
            raise
        except Exception as e:
            self.logger.error(f"FFmpeg unexpected error: {e}")
            raise

    def run_ffprobe(
        self, cmd: List[str], timeout: Optional[int] = None
    ) -> Tuple[int, str, str]:
        """
        Run ffprobe command.

        Returns:
            Tuple of (returncode, stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if command fails
            subprocess.TimeoutExpired: if timeout occurs
        """
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=timeout, check=True
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            self.logger.error(f"FFprobe error: {e.stderr}")
            raise
        except subprocess.TimeoutExpired as e:
            self.logger.error(f"FFprobe timeout after {timeout}s")
            raise
        except Exception as e:
            self.logger.error(f"FFprobe unexpected error: {e}")
            raise

    def run_ffmpeg_capture_output(self, cmd: List[str]) -> Tuple[str, str]:
        """
        Run ffmpeg and capture output (convenience method).

        Returns:
            Tuple of (stdout, stderr)

        Raises:
            subprocess.CalledProcessError: if command fails
        """
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout, result.stderr
````

## File: src/modules/video_helper/file_handler.py
````python
"""
File handler for temporary file management (video-specific).
"""

import os
import uuid
import shutil
from typing import Optional


class FileHandler:
    """Handles temporary file operations for video processing."""

    def __init__(self, temp_dir: str = "/tmp"):
        self.temp_dir = temp_dir

    def save_upload(self, file_storage, temp_id: str) -> str:
        """Save uploaded file to temporary location."""
        input_path = self.generate_temp_path(temp_id)
        file_storage.save(input_path)
        return input_path

    def save_upload_with_suffix(self, file_storage, temp_id: str, suffix: str) -> str:
        """Save uploaded file with specific suffix."""
        input_path = self.generate_temp_path(temp_id, suffix)
        file_storage.save(input_path)
        return input_path

    def copy_file(self, source_path: str, temp_id: str) -> str:
        """Copy a file to temporary location."""
        dest_path = self.generate_temp_path(temp_id, os.path.splitext(source_path)[1])
        shutil.copy2(source_path, dest_path)
        return dest_path

    def generate_temp_path(self, temp_id: str, suffix: str = "") -> str:
        """Generate a temporary file path."""
        return os.path.join(self.temp_dir, f"video_{temp_id}{suffix}")

    def cleanup(self, *file_paths: str, raise_error: bool = False):
        """Remove temporary files."""
        for path in file_paths:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception as e:
                if raise_error:
                    raise e
                # Silently ignore cleanup errors

    def exists(self, path: str) -> bool:
        """Check if file exists."""
        return os.path.exists(path)

    def get_size(self, path: str) -> int:
        """Get file size in bytes."""
        return os.path.getsize(path)
````

## File: src/modules/video_helper/video_creator.py
````python
"""
Video creator service - creates video from audio and image.
"""

import os
import uuid
from typing import Dict

from .file_handler import FileHandler
from .ffmpeg_executor import FFmpegExecutor
from .exceptions import VideoCreationError, FileNotFoundError


class VideoCreator:
    """Service for creating video from audio and image."""

    def __init__(
        self, ffmpeg_executor: FFmpegExecutor, file_handler: FileHandler, logger
    ):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler
        self.logger = logger

    def create(self, audio_path: str, image_path: str) -> Dict[str, str]:
        """
        Create video from audio and image.

        Args:
            audio_path: Path to audio file
            image_path: Path to image file

        Returns:
            Dictionary with output_path, output_filename, image_used, audio_source

        Raises:
            VideoCreationError: If creation fails
            FileNotFoundError: If input files do not exist
        """
        # Validate inputs
        if not self.file_handler.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        if not self.file_handler.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")

        self.logger.info(
            f"🎵 Recibida petición create-from-audio: audio_path={audio_path}, image_path={image_path}"
        )

        # Generate output filename and path
        output_filename = f"video_{uuid.uuid4()}.mp4"
        output_path = os.path.join("/tmp/videos", output_filename)

        # Ensure output directory exists
        os.makedirs("/tmp/videos", exist_ok=True)

        # Build command
        cmd = self._build_command(image_path, audio_path, output_path)

        self.logger.info(f"🎬 Comando: {' '.join(cmd)}")

        # Execute FFmpeg command
        try:
            self.ffmpeg_executor.run_ffmpeg(cmd, timeout=300, check=True)
        except Exception as e:
            # FFmpegExecutor already logs, but we need to raise domain-specific error
            raise VideoCreationError(f"Failed to create video: {str(e)}") from e

        self.logger.info(f"✅ Video creado exitosamente: {output_path}")

        return {
            "success": True,
            "output_path": output_path,
            "output_filename": output_filename,
            "image_used": os.path.basename(image_path),
            "audio_source": os.path.basename(audio_path),
        }

    def _build_command(
        self, image_path: str, audio_path: str, output_path: str
    ) -> list:
        """Build FFmpeg command for creating video from image and audio."""
        # Using preset p5 for GTX 960M, tuned for still image
        cmd = [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-i",
            image_path,
            "-i",
            audio_path,
            "-vf",
            "scale_cuda=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
            "-c:v",
            "h264_nvenc",
            "-preset",
            "p5",
            "-tune",
            "stillimage",
            "-rc",
            "cbr",
            "-b:v",
            "5000k",
            "-minrate",
            "5000k",
            "-maxrate",
            "5000k",
            "-bufsize",
            "10000k",
            "-g",
            "60",
            "-keyint_min",
            "60",
            "-sc_threshold",
            "0",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ac",
            "2",
            "-ar",
            "48000",
            "-shortest",
            output_path,
        ]
        return cmd
````

## File: src/modules/video_helper/video_optimizer.py
````python
"""
Video optimizer service - handles video optimization with GPU acceleration.
"""

import os
import shutil
import uuid
import time
from multiprocessing import Process
from typing import Dict, Any, Optional

from .file_handler import FileHandler
from .ffmpeg_executor import FFmpegExecutor
from .exceptions import VideoOptimizationError, FileNotFoundError


class VideoOptimizer:
    """Service for optimizing video files using FFmpeg with GPU acceleration."""

    def __init__(
        self,
        ffmpeg_executor: FFmpegExecutor,
        file_handler: FileHandler,
        process_manager,
        get_gpu_config_func,
        logger,
    ):
        self.ffmpeg_executor = ffmpeg_executor
        self.file_handler = file_handler
        self.process_manager = process_manager
        self.get_gpu_config = get_gpu_config_func
        self.logger = logger

    def launch_optimization(self, input_path: str, output_path: str) -> str:
        """
        Start video optimization process.

        Args:
            input_path: Path to input video file
            output_path: Path where output will be saved

        Returns:
            process_id: Unique identifier for the optimization process

        Raises:
            VideoOptimizationError: If optimization cannot be started
            FileNotFoundError: If input file does not exist
        """
        # Validate input exists
        if not self.file_handler.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        self.logger.info(
            f"📥 Recibida petición optimize: input={input_path}, output={output_path}"
        )

        # Check file size
        file_size = self.file_handler.get_size(input_path) / (1024 * 1024 * 1024)  # GB
        self.logger.info(f"📊 Tamaño del archivo: {file_size:.2f} GB")

        # Generate process ID
        process_id = str(uuid.uuid4())
        self.logger.info(f"🆔 Nuevo proceso: {process_id}")

        # Determine if file needs to be copied to /tmp for better performance
        original_input = input_path
        needs_copy = input_path.startswith("/downloads") or input_path.startswith(
            "~/downloads"
        )
        temp_input = input_path

        if needs_copy:
            filename = os.path.basename(input_path)
            temp_dir = "/tmp/ffmpeg_input"
            os.makedirs(temp_dir, exist_ok=True)
            temp_input = os.path.join(temp_dir, f"{process_id}_{filename}")
            self.logger.info(
                f"📁 Archivo en /downloads detectado - será copiado a {temp_input}"
            )
            try:
                shutil.copy2(input_path, temp_input)
            except Exception as e:
                raise VideoOptimizationError(f"Failed to copy input file: {e}") from e

        # Get GPU configuration
        gpu_config = self.get_gpu_config()

        # Build FFmpeg command
        cmd = self._build_command(
            temp_input if needs_copy else input_path, output_path, gpu_config
        )

        self.logger.info(f"🎬 Comando: {' '.join(cmd)}")

        # Create process entry in process manager
        process_data = {
            "id": process_id,
            "cmd": " ".join(cmd),
            "input": original_input,
            "input_for_ffmpeg": temp_input,
            "output": output_path,
            "status": "starting",
            "progress": 0,
            "start_time": time.time(),
            "logs": [],
            "total_duration": None,
            "gpu_config": gpu_config,
            "needs_copy": needs_copy,
            "copy_progress": 0,
        }
        self.process_manager.set(process_id, process_data)
        self.logger.info(f"[{process_id}] ✅ Proceso creado en diccionario compartido")

        # Attempt to get total duration
        self._set_total_duration(process_id, original_input)

        # Save initial state to file
        self.process_manager.save_to_file(process_id)
        self.logger.info(f"[{process_id}] 💾 Estado inicial guardado en archivo")

        # Start background process
        try:
            from ..ffmpeg_runner import run_ffmpeg

            p = Process(target=run_ffmpeg, args=(process_id, cmd))
            p.daemon = True
            p.start()
        except Exception as e:
            raise VideoOptimizationError(
                f"Failed to start optimization process: {e}"
            ) from e

        return process_id

    def _build_command(
        self, input_file: str, output_file: str, gpu_config: Dict[str, Any]
    ) -> list:
        """Build FFmpeg command with GPU acceleration."""
        cmd = [
            "ffmpeg",
            "-hwaccel",
            "cuda",
            "-hwaccel_output_format",
            "cuda",
            "-i",
            input_file,
            "-map",
            "0:v:0?",
            "-map",
            "0:a:0?",
            "-map",
            "0:s:0?",
            "-c:v",
            "h264_nvenc",
            "-preset",
            gpu_config["preset"],
            "-tune",
            "hq",
            "-rc",
            "vbr",
        ]

        # Multipass
        if gpu_config["multipass"] != "none":
            cmd.extend(["-multipass", gpu_config["multipass"]])

        # Video parameters
        cmd.extend(
            [
                "-cq",
                "28",
                "-b:v",
                "2500k",
                "-minrate",
                "1500k",
                "-maxrate",
                "3500k",
                "-bufsize",
                "7000k",
                "-g",
                "60",
                "-keyint_min",
                "60",
                "-sc_threshold",
                "0",
                "-bf",
                "3",
                "-rc-lookahead",
                gpu_config["lookahead"],
                "-profile:v",
                "high",
            ]
        )

        # Level if needed
        if gpu_config.get("include_level", False):
            cmd.extend(["-level", gpu_config["level"]])

        # Output parameters
        cmd.extend(
            [
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-ac",
                "2",
                "-ar",
                "48000",
                "-c:s",
                "copy",
                "-disposition:a:0",
                "default",
                "-f",
                "matroska",
                "-y",
                output_file,
            ]
        )

        return cmd

    def _set_total_duration(self, process_id: str, input_path: str) -> None:
        """Probe input file to get total duration and store in process info."""
        try:
            duration_cmd = [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                input_path,
            ]
            _, stdout, _ = self.ffmpeg_executor.run_ffprobe(duration_cmd)
            duration = float(stdout.strip())
            process = self.process_manager.get(process_id)
            if process:
                process["total_duration"] = duration
            self.logger.info(f"⏱️ Duración total: {duration:.2f} segundos")
        except Exception as e:
            self.logger.warning(f"⚠️ No se pudo obtener duración: {e}")
````

## File: src/modules/__init__.py
````python
"""
FFmpeg API Service - Módulos
"""
from .config import create_app, get_app, get_logger
from .gpu import get_gpu_preset_and_level
from .process_manager import ProcessManager, get_process_manager
from .ffmpeg_runner import run_ffmpeg
from .video_routes import register_video_routes
from .audio_routes import register_audio_routes
from .utils import format_duration

__all__ = [
    'create_app',
    'get_app',
    'get_logger',
    'get_gpu_preset_and_level',
    'ProcessManager',
    'get_process_manager',
    'run_ffmpeg',
    'register_video_routes',
    'register_audio_routes',
    'format_duration',
]
````

## File: src/modules/audio_routes.py
````python
"""
Módulo de rutas de audio - Refactorizado con principios SOLID.
Mantiene compatibilidad total con la API existente.
"""

import json
import logging
import os
import shutil
import uuid
from flask import jsonify, request, Response
from werkzeug.datastructures import FileStorage

logger = logging.getLogger("ffmpeg-api")

from .utils import format_duration

# Import services from audio_helper
from .audio_helper import (
    FileHandler,
    FFmpegExecutor,
    AudioInfoService,
    AudioConverter,
    AudioCleaner,
    AudioValidator,
    AudioStreamDetector,
    AudioValidationError,
    AudioConversionError,
    AudioInfoError,
)

# Constants
MAX_FILE_SIZE_MB = 25
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


# Initialize shared dependencies
_file_handler = FileHandler(temp_dir="/tmp")
_ffmpeg_executor = FFmpegExecutor(logger)


def register_audio_routes(app):
    """Registra las rutas de audio en la aplicación"""

    @app.route("/audio/info", methods=["POST"])
    def audio_info():
        """Devuelve metadata del audio usando ffprobe."""
        if "file" not in request.files:
            return jsonify({"error": "No se envió ningún archivo"}), 400

        file = request.files["file"]
        temp_id = str(uuid.uuid4())

        try:
            input_path = _file_handler.save_upload(file, temp_id)

            service = AudioInfoService(_ffmpeg_executor, _file_handler)
            info = service.get_audio_info(input_path)

            return jsonify(info)
        except AudioInfoError as e:
            logger.error(f"Audio info error: {e}")
            return jsonify({"error": "ffprobe error", "details": str(e)}), 500
        except Exception as e:
            logger.error(f"Unexpected error in audio_info: {e}")
            return jsonify({"error": "ffprobe error", "details": str(e)}), 500
        finally:
            _file_handler.cleanup(input_path)

    @app.route("/audio/convert", methods=["POST"])
    def convert_audio():
        """Convierte un archivo de audio a WAV 16kHz mono o MP3."""
        if "file" not in request.files:
            return jsonify({"error": "No se envió ningún archivo"}), 400

        fmt = request.form.get("format", "wav")  # wav o mp3

        file = request.files["file"]
        temp_id = str(uuid.uuid4())

        try:
            input_path = _file_handler.save_upload(file, temp_id)

            service = AudioConverter(_ffmpeg_executor, _file_handler)
            audio_data, mime_type, filename = service.convert(input_path, fmt, temp_id)

            return (
                audio_data,
                200,
                {
                    "Content-Type": mime_type,
                    "Content-Disposition": f"attachment; filename={filename}",
                },
            )
        except AudioConversionError as e:
            logger.error(f"Audio conversion error: {e}")
            return jsonify({"error": "FFmpeg error", "details": str(e)}), 500
        except Exception as e:
            logger.error(f"Unexpected error in convert_audio: {e}")
            return jsonify({"error": "FFmpeg error", "details": str(e)}), 500
        finally:
            _file_handler.cleanup(input_path)

    @app.route("/audio/convert-to-wav16k", methods=["POST"])
    def convert_to_wav16k():
        """Convierte cualquier archivo de audio a WAV 16kHz mono (formato estándar para transcripción).

        Acepta:
        - multipart/form-data con campo 'file' (límite 25 MB)
        - JSON con campo 'path' (ruta absoluta en el filesystem compartido, sin límite de tamaño)
        """
        input_path = None
        temp_id = None

        # Determinar origen: multipart (file) o JSON (path)
        if "file" in request.files:
            # Modo subida de archivo
            file = request.files["file"]

            # Validar tamaño (máximo 25 MB)
            file.seek(0, os.SEEK_END)
            file_size = file.tell()
            file.seek(0)

            if file_size > MAX_FILE_SIZE_BYTES:
                return jsonify(
                    {
                        "error": f"Archivo demasiado grande",
                        "max_size_mb": MAX_FILE_SIZE_MB,
                        "file_size_mb": round(file_size / (1024 * 1024), 2),
                    }
                ), 413  # Payload Too Large

            temp_id = str(uuid.uuid4())
            try:
                input_path = _file_handler.save_upload(file, temp_id)
            except Exception as e:
                logger.error(f"Error guardando archivo subido: {e}")
                return jsonify({"error": "No se pudo guardar el archivo"}), 500

        elif request.is_json:
            # Modo ruta (path-based)
            data = request.get_json()
            input_path = data.get("path")
            if not input_path:
                return jsonify({"error": "Se requiere 'path' en el JSON"}), 400
            if not os.path.exists(input_path):
                return jsonify({"error": f"Archivo no encontrado: {input_path}"}), 404
        else:
            return jsonify({"error": "No se envió archivo ni ruta válida"}), 400

        # Convertir a WAV16k
        try:
            service = AudioConverter(_ffmpeg_executor, _file_handler)
            audio_data, mime_type, filename = service.convert_to_wav16k_mono(
                input_path, temp_id or "path_upload"
            )

            return (
                audio_data,
                200,
                {
                    "Content-Type": mime_type,
                    "Content-Disposition": f"attachment; filename={filename}",
                },
            )
        except AudioConversionError as e:
            logger.error(f"Audio conversion error: {e}")
            return jsonify({"error": "FFmpeg error", "details": str(e)}), 500
        except Exception as e:
            logger.error(f"Unexpected error in convert_to_wav16k: {e}")
            return jsonify({"error": "FFmpeg error", "details": str(e)}), 500
        finally:
            # Solo limpiar archivos subidos temporales; los archivos por ruta NO se borran
            if temp_id and input_path:
                try:
                    _file_handler.cleanup(input_path)
                except Exception:
                    pass

    @app.route("/audio/convert-to-mp3", methods=["POST"])
    def convert_to_mp3():
        """
        Convierte un archivo de audio a MP3 (compatible con cliente legacy).
        Reemplaza el subprocess.run directo del cliente.
        """
        data = request.json
        input_path = data.get("path")

        if not input_path:
            return jsonify({"error": "Se requiere la ruta del archivo"}), 400

        if not os.path.exists(input_path):
            return jsonify({"error": f"Archivo no encontrado: {input_path}"}), 404

        try:
            service = AudioConverter(_ffmpeg_executor, _file_handler)
            output_path = service.convert_to_mp3_file(input_path, delete_original=True)
            return jsonify({"output": output_path}), 200
        except AudioConversionError as e:
            logger.error(f"MP3 conversion error: {e}")
            return jsonify({"error": str(e)}), 500
        except Exception as e:
            logger.error(f"Unexpected error in convert_to_mp3: {e}")
            return jsonify({"error": str(e)}), 500

    @app.route("/audio/has-audio-stream", methods=["POST"])
    def has_audio_stream():
        """
        Verifica si un archivo de video/audio contiene un stream de audio.
        Reemplaza el subprocess de ffprobe del cliente.
        """
        data = request.json
        file_path = data.get("path")

        if not file_path:
            return jsonify({"error": "Se requiere la ruta del archivo"}), 400

        if not os.path.exists(file_path):
            return jsonify({"error": f"Archivo no encontrado: {file_path}"}), 404

        try:
            detector = AudioStreamDetector(_ffmpeg_executor)
            has_audio = detector.has_audio_stream(file_path)
            return jsonify({"has_audio": has_audio})
        except Exception as e:
            logger.error(f"Error checking audio stream: {e}")
            return jsonify({"error": str(e)}), 500

    @app.route("/audio/clean", methods=["POST"])
    def clean_audio():
        """Limpia un archivo de audio: normaliza volumen y convierte a formato estándar."""
        if "file" not in request.files:
            return jsonify({"error": "No se envió ningún archivo"}), 400

        file = request.files["file"]
        temp_id = str(uuid.uuid4())

        try:
            input_path = _file_handler.save_upload(file, temp_id)

            service = AudioCleaner(_ffmpeg_executor, _file_handler, logger, timeout=60)
            audio_data, mime_type, filename = service.clean(input_path, temp_id)

            return (
                audio_data,
                200,
                {
                    "Content-Type": mime_type,
                    "Content-Disposition": f"attachment; filename={filename}",
                },
            )
        except Exception as e:
            logger.error(f"Error in clean_audio: {e}")
            # Fallback: return original
            try:
                with open(input_path, "rb") as f:
                    data = f.read()
                return (
                    data,
                    200,
                    {
                        "Content-Type": "audio/wav",
                        "Content-Disposition": "attachment; filename=original.wav",
                    },
                )
            except Exception as fallback_error:
                logger.error(f"Fallback failed: {fallback_error}")
                return jsonify({"error": "Failed to process audio"}), 500
        finally:
            _file_handler.cleanup(input_path)

    @app.route("/audio/validate", methods=["POST"])
    def validate_audio():
        """
        Valida si un archivo de audio es apto para transcripción.
        Analiza duración, calidad, formato y detecta si hay voz.
        """
        if "file" not in request.files:
            return jsonify({"error": "No se envió ningún archivo"}), 400

        file = request.files["file"]
        temp_id = str(uuid.uuid4())

        try:
            input_path = _file_handler.save_upload(file, temp_id)

            service = AudioValidator(_ffmpeg_executor, _file_handler, format_duration)
            result = service.validate(input_path)

            return jsonify(result)
        except AudioValidationError as e:
            logger.error(f"Validation error: {e}")
            return jsonify(
                {
                    "valid": False,
                    "error": "Error analizando el audio",
                    "details": str(e),
                }
            ), 500
        except Exception as e:
            logger.error(f"Unexpected error in validate_audio: {e}")
            return jsonify(
                {
                    "valid": False,
                    "error": "Error interno al validar el audio",
                    "details": str(e),
                }
            ), 500
        finally:
            _file_handler.cleanup(input_path)

    @app.route("/audio/validate-by-path", methods=["POST"])
    def validate_audio_by_path():
        """Valida un audio por su ruta en el sistema de archivos."""
        data = request.json
        file_path = data.get("path")

        if not file_path:
            return jsonify({"error": "Se requiere la ruta del archivo"}), 400

        if not os.path.exists(file_path):
            return jsonify({"error": f"Archivo no encontrado: {file_path}"}), 404

        # Copy to temp and validate
        temp_id = str(uuid.uuid4())
        temp_path = _file_handler.generate_temp_path(temp_id)

        try:
            _file_handler.copy_file(file_path, temp_id)
            service = AudioValidator(_ffmpeg_executor, _file_handler, format_duration)
            result = service.validate(temp_path)
            return jsonify(result)
        except Exception as e:
            logger.error(f"Error validating by path: {e}")
            return jsonify(
                {
                    "valid": False,
                    "error": "Error analizando el audio",
                    "details": str(e),
                }
            ), 500
        finally:
            _file_handler.cleanup(temp_path)

    @app.route("/audio/convert-by-path", methods=["POST"])
    def convert_audio_by_path():
        """Convierte un archivo de audio por su ruta en el sistema a MP3."""
        data = request.json
        input_path = data.get("path")
        fmt = data.get("format", "mp3")

        if not input_path:
            return jsonify({"error": "Se requiere la ruta del archivo"}), 400

        if not os.path.exists(input_path):
            return jsonify({"error": f"Archivo no encontrado: {input_path}"}), 404

        output_path = os.path.splitext(input_path)[0] + f".{fmt}"

        cmd = [
            "ffmpeg",
            "-threads",
            "0",
            "-i",
            input_path,
            "-vn",
            "-acodec",
            "libmp3lame",
            "-q:a",
            "9",  # VBR mínimo, tamaño reducido
            "-y",
            output_path,
        ]

        try:
            _ffmpeg_executor.run_ffmpeg(cmd, check=True)
            os.remove(input_path)
            return jsonify({"output": output_path}), 200
        except Exception as e:
            logger.error(f"Convert by path error: {e}")
            return jsonify({"error": str(e)}), 500
````

## File: src/modules/config.py
````python
"""
Módulo de configuración de la aplicación Flask
"""
import logging
from flask import Flask
from flask_cors import CORS


def create_app():
    """Crea y configura la aplicación Flask"""
    app = Flask(__name__)
    CORS(app)
    
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("ffmpeg-api")
    
    return app


# Instancia global de la aplicación (para uso en otros módulos)
_app_instance = None


def init_app():
    """Inicializa la aplicación global"""
    global _app_instance
    _app_instance = create_app()
    return _app_instance


def get_app():
    """Obtiene la instancia de la aplicación"""
    global _app_instance
    if _app_instance is None:
        _app_instance = init_app()
    return _app_instance


def get_logger():
    """Obtiene el logger de la aplicación"""
    return logging.getLogger("ffmpeg-api")
````

## File: src/modules/ffmpeg_runner.py
````python
"""
Módulo de ejecución de FFmpeg con cálculo de progreso y fallback
Versión definitiva: usa -map 0 para incluir todos los streams
"""
import json
import logging
import os
import re
import subprocess
import threading
import time
from .process_manager import get_process_manager

logger = logging.getLogger("ffmpeg-api")

def get_audio_tracks(input_path):
    """
    Detecta pistas de audio y devuelve el índice de la pista en español.
    """
    try:
        cmd = ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_streams', input_path]
        result = subprocess.check_output(cmd, text=True)
        data = json.loads(result)
        
        first_audio = None
        spanish_audio = None
        
        for i, stream in enumerate(data['streams']):
            if stream['codec_type'] == 'audio':
                tags = stream.get('tags', {})
                title = tags.get('title', '')
                language = tags.get('language', '')
                
                logger.info(f"🎵 Stream {i}: audio, title='{title}', language='{language}'")
                
                if first_audio is None:
                    first_audio = i
                
                if title == 'Español' or language == 'spa':
                    spanish_audio = i
                    logger.info(f"🎵 ✅ Español encontrado en stream {i}")
                    break
        
        selected_index = spanish_audio if spanish_audio is not None else (first_audio if first_audio is not None else 0)
        reason = "español" if spanish_audio is not None else ("primera pista" if first_audio is not None else "fallback")
        
        logger.info(f"🎵 📌 Seleccionado audio índice {selected_index} ({reason})")
        
        return {
            'selected_track_index': selected_index,
            'selected_reason': reason
        }
        
    except Exception as e:
        logger.error(f"❌ Error analizando audio: {e}")
        return {'selected_track_index': 0, 'selected_reason': 'error'}

def build_ffmpeg_command(input_path, output_path, gpu_config, audio_strategy='aac'):
    """
    Construye el comando FFmpeg SIN subtítulos para evitar problemas
    """
    logger.info(f"🎵 Construyendo comando con estrategia de audio: {audio_strategy}")
    
    cmd = [
        "ffmpeg",
        "-hwaccel", "cuda",
        "-i", input_path,
        "-map", "0:v:0",                    # Solo el primer video
        "-map", "0:a?",                     # Todos los audios
        "-sn",                              # SIN subtítulos (evita problemas)
        "-c:v", "h264_nvenc",
        "-preset", gpu_config["preset"],
        "-rc", "vbr",
        "-tune", "hq",
    ]
    
    # Parámetros de video
    if gpu_config["multipass"] != "none":
        cmd.extend(["-multipass", gpu_config["multipass"]])
    
    cmd.extend([
        "-cq", "28",
        "-b:v", "1800k",
        "-maxrate", "2200k",
        "-bufsize", "4400k",
        "-rc-lookahead", gpu_config["lookahead"],
        "-profile:v", "high",
    ])
    
    if gpu_config.get("include_level", False):
        cmd.extend(["-level", gpu_config["level"]])
    
    cmd.extend([
        "-pix_fmt", "yuv420p",
        "-g", "120",
    ])
    
    # Configuración de audio según estrategia
    if audio_strategy == 'aac':
        cmd.extend(["-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "48000"])
    elif audio_strategy == 'aac_low':
        cmd.extend(["-c:a", "aac", "-b:a", "96k", "-ac", "2", "-ar", "44100"])
    elif audio_strategy == 'copy':
        cmd.extend(["-c:a", "copy"])
    elif audio_strategy == 'mp3':
        cmd.extend(["-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2"])
    else:
        cmd.extend(["-c:a", "aac", "-b:a", "128k", "-ac", "2", "-ar", "48000"])
    
    # Subtítulos: copiar sin modificar
    cmd.extend([
        "-c:s", "copy",
        "-f", "matroska",
        "-y",
        output_path
    ])
    
    return cmd

def run_ffmpeg(process_id, cmd):
    """Ejecuta FFmpeg con fallback automático entre estrategias de audio"""
    process_manager = get_process_manager()
    
    def save_status(status, **kwargs):
        try:
            process = process_manager.get(process_id)
            if process:
                process["status"] = status
                for key, value in kwargs.items():
                    process[key] = value
                with open(f"/tmp/ffmpeg_status_{process_id}.json", 'w') as f:
                    json.dump(dict(process), f)
                logger.info(f"[{process_id}] 💾 Estado: {status}")
            else:
                basic_info = {"status": status, **kwargs}
                with open(f"/tmp/ffmpeg_status_{process_id}.json", 'w') as f:
                    json.dump(basic_info, f)
        except Exception as e:
            logger.error(f"[{process_id}] ❌ Error guardando: {e}")
    
    logger.info(f"[{process_id}] 🚀 Iniciando optimización")
    
    process_info = process_manager.get(process_id)
    if not process_info:
        process_info = process_manager.get_from_file(process_id)
    
    if not process_info:
        logger.error(f"[{process_id}] ❌ No se pudo obtener process_info")
        return
    
    total_duration = process_info.get("total_duration")
    input_path = process_info.get("input", "")
    output_path = process_info.get("output", "")
    
    # Obtener duración si no está
    if not total_duration:
        try:
            duration_cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                           "-of", "default=noprint_wrappers=1:nokey=1", input_path]
            result = subprocess.run(duration_cmd, capture_output=True, text=True, timeout=10)
            if result.returncode == 0 and result.stdout.strip():
                total_duration = float(result.stdout.strip())
                process_info["total_duration"] = total_duration
                logger.info(f"[{process_id}] ⏱️ Duración: {total_duration:.2f}s")
        except Exception as e:
            logger.warning(f"[{process_id}] ⚠️ No se pudo obtener duración: {e}")
    
    # Configuración GPU
    from .gpu import get_gpu_preset_and_level
    gpu_config = get_gpu_preset_and_level()
    
    # Estrategias en orden
    strategies = [
        ('aac', 'AAC estándar'),
        ('aac_low', 'AAC baja calidad'),
        ('copy', 'Copiar audio original'),
        ('mp3', 'MP3 fallback')
    ]
    
    for strategy, strategy_name in strategies:
        logger.info(f"[{process_id}] 🔄 Probando: {strategy_name}")
        
        new_cmd = build_ffmpeg_command(input_path, output_path, gpu_config, strategy)
        logger.info(f"[{process_id}] 🎬 Comando: {' '.join(new_cmd)}")
        save_status("running", progress=0)
        
        try:
            proc = subprocess.Popen(
                new_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                bufsize=1
            )
            
            process_info["pid"] = proc.pid
            stderr_lines = []
            
            def read_stderr():
                for line in iter(proc.stderr.readline, ''):
                    line = line.strip()
                    if line:
                        stderr_lines.append(line)
                        if "logs" not in process_info:
                            process_info["logs"] = []
                        process_info["logs"].append(line)
                        if len(process_info["logs"]) > 100:
                            process_info["logs"] = process_info["logs"][-100:]
                        
                        # Calcular progreso
                        if total_duration and "time=" in line:
                            try:
                                match = re.search(r'time=(\d{2}):(\d{2}):(\d{2})\.', line)
                                if match:
                                    h, m, s = int(match.group(1)), int(match.group(2)), int(match.group(3))
                                    current = h * 3600 + m * 60 + s
                                    progress = (current / total_duration) * 100
                                    process_info["progress"] = min(100, progress)
                            except:
                                pass
            
            stderr_thread = threading.Thread(target=read_stderr)
            stderr_thread.daemon = True
            stderr_thread.start()
            
            return_code = proc.wait()
            stderr_thread.join(timeout=2)
            
            if return_code == 0:
                save_status("completed", progress=100)
                logger.info(f"[{process_id}] ✅ Éxito con {strategy_name}")
                return
            else:
                error_msg = f"FFmpeg error: {' '.join(stderr_lines[-5:])}" if stderr_lines else f"Código {return_code}"
                logger.warning(f"[{process_id}] ⚠️ {error_msg}")
                
        except Exception as e:
            logger.error(f"[{process_id}] ❌ Excepción: {e}")
            continue
    
    save_status("error", error="Todas las estrategias fallaron")
    logger.error(f"[{process_id}] ❌ Falló")
````

## File: src/modules/gpu.py
````python
"""
Módulo de detección de GPU y configuración de presets
"""
import subprocess
import logging

logger = logging.getLogger("ffmpeg-api")


def get_gpu_preset_and_level():
    """Detectar GPU y devolver preset y configuración adecuada"""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            gpu_name = result.stdout.strip().split('\n')[0]
            logger.info(f"✅  GPU detectada: {gpu_name}")
            
            # GPUs Maxwell (9xxM) - NO incluir level, preset p4
            if any(model in gpu_name for model in ["960M", "950M", "860M", "GTX 9"]):
                logger.info("🔧 GPU Maxwell detectada - preset p4, sin level")
                return {
                    "preset": "p4",
                    "include_level": False,
                    "multipass": "none",
                    "lookahead": "16"
                }
            # GPUs Pascal (10xx) - incluir level 4.1, preset p6
            elif any(model in gpu_name for model in ["1050", "1060", "1070", "1080", "GTX 10"]):
                logger.info("🔧 GPU Pascal detectada - preset p6, level 4.1")
                return {
                    "preset": "p6",
                    "include_level": True,
                    "level": "4.1",
                    "multipass": "fullres",
                    "lookahead": "32"
                }
            # GPUs Turing/Ampere (20xx, 30xx, 40xx) - preset p7, level 4.1
            else:
                logger.info("🔧 GPU moderna detectada - preset p7, level 4.1")
                return {
                    "preset": "p7",
                    "include_level": True,
                    "level": "4.1",
                    "multipass": "fullres",
                    "lookahead": "32"
                }
        else:
            logger.warning("⚠️ No se detectó GPU NVIDIA - usando valores seguros")
            return {
                "preset": "p4",
                "include_level": False,
                "multipass": "none",
                "lookahead": "16"
            }
    except Exception as e:
        logger.error(f"❌  Error detectando GPU: {e}")
        return {
            "preset": "p4",
            "include_level": False,
            "multipass": "none",
            "lookahead": "16"
        }
````

## File: src/modules/process_manager.py
````python
"""
Módulo de gestión de procesos y almacenamiento en memoria
"""
import json
import logging
import os
from multiprocessing import Manager

logger = logging.getLogger("ffmpeg-api")


class ProcessManager:
    """Gestor de procesos activos con almacenamiento en memoria y archivos"""
    
    def __init__(self):
        self._manager = Manager()
        self._processes = self._manager.dict()
    
    @property
    def processes(self):
        """Acceso al diccionario de procesos"""
        return self._processes
    
    def get(self, process_id):
        """Obtiene un proceso por su ID"""
        return self._processes.get(process_id)
    
    def set(self, process_id, data):
        """Establece los datos de un proceso"""
        self._processes[process_id] = self._manager.dict(data)
    
    def update(self, process_id, status, **kwargs):
        """Actualiza el estado del proceso"""
        if process_id in self._processes:
            self._processes[process_id]["status"] = status
            for key, value in kwargs.items():
                self._processes[process_id][key] = value
            # Guardar en archivo para visibilidad entre procesos
            try:
                status_file = f"/tmp/ffmpeg_status_{process_id}.json"
                with open(status_file, 'w') as f:
                    json.dump(dict(self._processes[process_id]), f)
            except Exception as e:
                logger.error(f"[update_process_status] Error guardando archivo: {e}")
    
    def get_from_file(self, process_id):
        """Obtiene el proceso desde el archivo si no está en memoria"""
        status_file = f"/tmp/ffmpeg_status_{process_id}.json"
        if os.path.exists(status_file):
            try:
                with open(status_file, 'r') as f:
                    process = json.load(f)
                    # Actualizar memoria
                    try:
                        self._processes[process_id] = self._manager.dict(process)
                    except:
                        pass
                return process
            except Exception as e:
                logger.error(f"[{process_id}] Error leyendo archivo de estado: {e}")
        return None
    
    def save_to_file(self, process_id, data=None):
        """Guarda el estado del proceso en archivo"""
        try:
            status_file = f"/tmp/ffmpeg_status_{process_id}.json"
            if data is None:
                data = dict(self._processes.get(process_id, {}))
            with open(status_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            logger.error(f"[{process_id}] Error guardando estado: {e}")
    
    def list_active(self):
        """Lista los procesos activos"""
        active = []
        for pid, p in self._processes.items():
            status = p.get("status", "unknown")
            if status in ["starting", "running", "copying"]:
                active.append({
                    "id": pid,
                    "status": status,
                    "progress": p.get("progress", 0)
                })
        return active


# Instancia global del gestor de procesos
_process_manager = None


def get_process_manager():
    """Obtiene la instancia global del gestor de procesos"""
    global _process_manager
    if _process_manager is None:
        _process_manager = ProcessManager()
    return _process_manager
````

## File: src/modules/utils.py
````python
"""
Módulo de utilidades
"""


def format_duration(seconds):
    """Formatea segundos a formato HH:MM:SS"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
````

## File: src/modules/video_routes.py
````python
"""
Módulo de rutas de video - Refactorizado con principios SOLID.
Mantiene compatibilidad total con la API existente.
"""

import logging
import time
import os
import subprocess
from flask import jsonify, request

logger = logging.getLogger("ffmpeg-api")

from .gpu import get_gpu_preset_and_level
from .process_manager import get_process_manager
from .video_helper import (
    FileHandler,
    FFmpegExecutor,
    VideoOptimizer,
    VideoCreator,
    VideoOptimizationError,
    VideoCreationError,
    FileNotFoundError,
)

# Initialize shared dependencies
_file_handler = FileHandler(temp_dir="/tmp")
_ffmpeg_executor = FFmpegExecutor(logger)
_process_manager = get_process_manager()

# Initialize video services
_video_optimizer = VideoOptimizer(
    _ffmpeg_executor, _file_handler, _process_manager, get_gpu_preset_and_level, logger
)
_video_creator = VideoCreator(_ffmpeg_executor, _file_handler, logger)


def register_video_routes(app):
    """Registra las rutas de video en la aplicación"""

    @app.route("/health", methods=["GET"])
    def health():
        """Health check"""
        return jsonify({"status": "UP", "service": "ffmpeg-api"})

    @app.route("/gpu-status", methods=["GET"])
    def gpu_status():
        """Verificar disponibilidad de GPU"""
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0 and result.stdout.strip():
                gpu_name = result.stdout.strip().split("\n")[0]
                logger.info(f"✅  GPU detectada: {gpu_name}")
                return jsonify(
                    {"success": True, "gpu_available": True, "gpu_name": gpu_name}
                )
            else:
                logger.warning("⚠️ No se detectó GPU NVIDIA")
                return jsonify({"success": True, "gpu_available": False})
        except Exception as e:
            logger.error(f"❌  Error verificando GPU: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

    @app.route("/optimize", methods=["POST"])
    def optimize():
        """Iniciar optimización de video con parámetros específicos"""
        data = request.json
        input_path = data.get("input")
        output_path = data.get("output")

        if not input_path or not output_path:
            logger.error("❌  input y output son requeridos")
            return jsonify({"error": "input y output son requeridos"}), 400

        try:
            process_id = _video_optimizer.launch_optimization(input_path, output_path)
            return jsonify(
                {
                    "success": True,
                    "process_id": process_id,
                    "message": "Optimización iniciada",
                }
            )
        except FileNotFoundError as e:
            logger.error(f"❌ Input file not found: {e}")
            return jsonify({"error": str(e)}), 404
        except VideoOptimizationError as e:
            logger.error(f"❌ Optimization error: {e}")
            return jsonify({"error": str(e)}), 500
        except Exception as e:
            logger.error(f"❌ Unexpected error in optimize: {e}")
            return jsonify({"error": "Internal server error"}), 500

    @app.route("/status/<process_id>", methods=["GET"])
    def get_status(process_id):
        """Obtiene el estado de un proceso"""
        process_manager = get_process_manager()
        process = process_manager.get(process_id)

        # Si no está en memoria, intentar leer del archivo
        if not process:
            process = process_manager.get_from_file(process_id)

        if not process:
            logger.warning(f"⚠️ Proceso no encontrado: {process_id}")
            return jsonify({"error": "Process not found"}), 404

        # LOG IMPORTANTE: Ver qué estado se está devolviendo
        logger.info(
            f"[{process_id}] 📤 Devolviendo status: {process.get('status')}, progress: {process.get('progress', 0)}"
        )

        # Calcular ETA si está running y tiene progreso
        eta_seconds = None
        if process.get("status") == "running" and process.get("progress", 0) > 0:
            elapsed = time.time() - process.get("start_time", time.time())
            progress = process.get("progress", 0)
            if progress > 0:
                total_estimated = (elapsed / progress) * 100
                eta_seconds = int(total_estimated - elapsed)

        response = {
            "success": True,
            "process_id": process_id,
            "status": process.get("status"),
            "progress": round(process.get("progress", 0), 1),
            "logs": process.get("logs", [])[-50:],
            "input_file": os.path.basename(process.get("input", "")),
            "output_file": os.path.basename(process.get("output", "")),
            "eta_seconds": eta_seconds,
            "error": process.get("error"),
        }

        return jsonify(response)

    @app.route("/active", methods=["GET"])
    def list_active():
        """Listar procesos activos"""
        process_manager = get_process_manager()
        active = process_manager.list_active()
        logger.info(f"📋 Procesos activos: {len(active)}")
        return jsonify({"success": True, "active": active})

    @app.route("/cancel/<process_id>", methods=["POST"])
    def cancel_process(process_id):
        """Cancelar un proceso"""
        process_manager = get_process_manager()
        process = process_manager.get(process_id)
        if process and process.get("pid"):
            try:
                import signal

                os.kill(process.get("pid"), signal.SIGTERM)  # SIGTERM
                process["status"] = "cancelled"
                logger.info(f"[{process_id}] ⛔  Proceso cancelado")
                return jsonify({"success": True, "message": "Proceso cancelado"})
            except Exception as e:
                logger.error(f"[{process_id}] ❌  Error cancelando: {e}")

        logger.warning(f"⚠️ Cancelación no implementada para {process_id}")
        return jsonify({"error": "Not implemented"}), 501

    @app.route("/create-from-audio", methods=["POST"])
    def create_from_audio():
        """Crear video a partir de un audio y una imagen proporcionada"""
        data = request.json
        audio_path = data.get("audio_path")
        image_path = data.get("image_path")

        if not audio_path or not image_path:
            logger.error("❌ audio_path e image_path son requeridos")
            return jsonify({"error": "audio_path e image_path son requeridos"}), 400

        try:
            result = _video_creator.create(audio_path, image_path)
            return jsonify(result), 200
        except FileNotFoundError as e:
            logger.error(f"❌ File not found: {e}")
            return jsonify({"error": str(e)}), 404
        except VideoCreationError as e:
            logger.error(f"❌ Video creation error: {e}")
            return jsonify({"error": str(e)}), 500
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return jsonify({"error": str(e)}), 500
````

## File: tests/__init__.py
````python
# tests/__init__.py
# Empty file to make tests a package
````

## File: tests/conftest.py
````python
# tests/conftest.py
import os
import sys
import pytest
from unittest.mock import MagicMock, patch

# Add src directory to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

# Mock flask_cors before importing modules to avoid dependency
mock_flask_cors = MagicMock()
sys.modules["flask_cors"] = mock_flask_cors
sys.modules["flask_cors.CORS"] = mock_flask_cors.CORS

# Now safe to import Flask and modules
from flask import Flask
from modules.audio_helper.audio_converter import AudioConverter
from modules.audio_helper.audio_stream_detector import AudioStreamDetector
from modules.audio_helper.audio_info_service import AudioInfoService
from modules.audio_helper.audio_validator import AudioValidator
from modules.audio_helper.audio_cleaner import AudioCleaner
from modules.audio_helper.file_handler import FileHandler
from modules.audio_helper.ffmpeg_executor import FFmpegExecutor
from modules.audio_helper.audio_stream_detector import AudioStreamDetector
from modules.audio_helper.audio_info_service import AudioInfoService
from modules.audio_helper.audio_validator import AudioValidator
from modules.audio_helper.audio_cleaner import AudioCleaner
from modules.audio_helper.file_handler import FileHandler
from modules.audio_helper.ffmpeg_executor import FFmpegExecutor


@pytest.fixture
def mock_ffmpeg_executor():
    """Mock FFmpegExecutor for isolated testing."""
    executor = MagicMock(spec=FFmpegExecutor)

    # Default run_ffprobe returns JSON with audio info (no side_effect, just return_value)
    # Tests can override executor.run_ffprobe.return_value as needed
    executor.run_ffprobe.return_value = (0, "", "")

    # Default run_ffmpeg success
    executor.run_ffmpeg.return_value = (0, "", "")

    return executor


@pytest.fixture
def mock_file_handler():
    """Mock FileHandler for isolated testing."""
    handler = MagicMock(spec=FileHandler)
    handler.save_upload.return_value = "/tmp/test_upload_123"
    handler.generate_temp_path.return_value = "/tmp/test_123"
    handler.exists.return_value = True
    handler.get_size.return_value = 1024
    handler.cleanup.return_value = None
    handler.copy_file.return_value = "/tmp/test_copy_123"
    return handler


@pytest.fixture
def audio_converter(mock_ffmpeg_executor, mock_file_handler):
    """AudioConverter instance with mocked dependencies."""
    return AudioConverter(mock_ffmpeg_executor, mock_file_handler)


@pytest.fixture
def audio_stream_detector(mock_ffmpeg_executor):
    """AudioStreamDetector instance with mocked dependencies."""
    return AudioStreamDetector(mock_ffmpeg_executor)


@pytest.fixture
def audio_info_service(mock_ffmpeg_executor, mock_file_handler):
    """AudioInfoService instance with mocked dependencies."""
    return AudioInfoService(mock_ffmpeg_executor, mock_file_handler)


@pytest.fixture
def audio_validator(mock_ffmpeg_executor, mock_file_handler):
    """AudioValidator instance with mocked dependencies."""
    return AudioValidator(
        mock_ffmpeg_executor,
        mock_file_handler,
        lambda x: f"{int(x // 60):02d}:{int(x % 60):02d}",
    )


@pytest.fixture
def audio_cleaner(mock_ffmpeg_executor, mock_file_handler):
    """AudioCleaner instance with mocked dependencies."""
    mock_logger = MagicMock()
    return AudioCleaner(
        mock_ffmpeg_executor, mock_file_handler, mock_logger, timeout=60
    )


@pytest.fixture
def app():
    """Create isolated Flask app for testing audio routes."""
    from flask import Flask
    import logging

    # Create test app
    app = Flask(__name__)
    app.config["TESTING"] = True

    # Setup logger
    logger = logging.getLogger("test-logger")
    logger.addHandler(logging.NullHandler())

    # Create real instances with mocked dependencies (will be patched later)
    file_handler = FileHandler(temp_dir="/tmp")
    ffmpeg_executor = FFmpegExecutor(logger)

    # Import and register routes
    from modules.audio_routes import register_audio_routes

    register_audio_routes(app)

    return app


@pytest.fixture
def client(app, mock_ffmpeg_executor, mock_file_handler):
    """Flask test client with dependencies mocked."""
    # Patch the global instances in audio_routes module
    with (
        patch("modules.audio_routes._ffmpeg_executor", mock_ffmpeg_executor),
        patch("modules.audio_routes._file_handler", mock_file_handler),
    ):
        with app.test_client() as client:
            yield client
````

## File: tests/test_audio_helper.py
````python
# tests/test_audio_helper.py
import os
import json
import pytest
from unittest.mock import patch, MagicMock
from modules.audio_helper.audio_converter import AudioConverter
from modules.audio_helper.audio_stream_detector import AudioStreamDetector
from modules.audio_helper.audio_info_service import AudioInfoService
from modules.audio_helper.audio_validator import AudioValidator
from modules.audio_helper.audio_cleaner import AudioCleaner
from modules.audio_helper.exceptions import AudioConversionError


class TestAudioConverter:
    """Tests for AudioConverter service."""

    def test_convert_to_wav16k_mono_success(
        self, audio_converter, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test successful conversion to WAV 16kHz mono."""
        # Arrange
        input_path = "/tmp/test_input.mp3"
        temp_id = "test123"
        output_path = "/tmp/test_123.wav"
        fake_audio_data = b"fake wav audio data"

        # Mock file existence
        mock_file_handler.exists.return_value = True
        mock_file_handler.generate_temp_path.return_value = output_path

        # Mock open to simulate reading the output file
        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(
            return_value=MagicMock(read=MagicMock(return_value=fake_audio_data))
        )
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        # Act with open patched
        with patch("builtins.open", mock_open):
            audio_data, mime_type, filename = audio_converter.convert_to_wav16k_mono(
                input_path, temp_id
            )

        # Assert
        assert audio_data == fake_audio_data
        assert mime_type == "audio/wav"
        assert filename == "converted.wav"
        mock_ffmpeg_executor.run_ffmpeg.assert_called_once()
        call_args = mock_ffmpeg_executor.run_ffmpeg.call_args[0][0]
        assert "-ac" in call_args and "1" in call_args
        assert "-ar" in call_args and "16000" in call_args

    def test_convert_to_mp3_file_success(
        self, audio_converter, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test successful conversion to MP3 file."""
        input_path = "/tmp/test_input.wav"
        output_path = "/tmp/test_input.mp3"
        fake_mp3_data = b"fake mp3 audio data"

        mock_file_handler.exists.return_value = True
        mock_file_handler.generate_temp_path.return_value = output_path

        # Mock open to simulate reading the output file
        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(
            return_value=MagicMock(read=MagicMock(return_value=fake_mp3_data))
        )
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        # Act
        with patch("builtins.open", mock_open):
            result_path = audio_converter.convert_to_mp3_file(
                input_path, delete_original=False
            )

        # Assert
        assert result_path == output_path
        mock_ffmpeg_executor.run_ffmpeg.assert_called_once()
        call_args = mock_ffmpeg_executor.run_ffmpeg.call_args[0][0]
        assert "-acodec" in call_args and "libmp3lame" in call_args
        assert "-b:a" in call_args and "192k" in call_args

    def test_convert_to_mp3_file_with_delete(
        self, audio_converter, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test MP3 conversion with original deletion."""
        input_path = "/tmp/test_input.ogg"
        output_path = "/tmp/test_input.mp3"

        mock_file_handler.exists.return_value = True
        mock_file_handler.generate_temp_path.return_value = output_path

        # Act
        result_path = audio_converter.convert_to_mp3_file(
            input_path, delete_original=True
        )

        # Assert
        assert result_path == output_path
        mock_file_handler.cleanup.assert_called_with(input_path)

    def test_convert_to_mp3_file_input_not_found(
        self, audio_converter, mock_file_handler
    ):
        """Test MP3 conversion with non-existent input."""
        mock_file_handler.exists.return_value = False

        with pytest.raises(AudioConversionError) as excinfo:
            audio_converter.convert_to_mp3_file("/nonexistent/file.wav")

        assert "not found" in str(excinfo.value).lower()

    def test_convert_unsupported_format(self, audio_converter):
        """Test conversion with unsupported format raises error."""
        with pytest.raises(AudioConversionError) as excinfo:
            audio_converter.convert("/input.wav", "flac", "temp123")

        assert "Unsupported format" in str(excinfo.value)


class TestAudioStreamDetector:
    """Tests for AudioStreamDetector service."""

    def test_has_audio_stream_with_audio(
        self, audio_stream_detector, mock_ffmpeg_executor
    ):
        """Test detection when audio stream exists."""
        file_path = "/tmp/video_with_audio.mp4"

        # Mock file existence
        with patch("os.path.exists", return_value=True):
            # Mock returns stdout with audio indication
            mock_ffmpeg_executor.run_ffprobe.return_value = (0, "audio", "")

            # Act
            result = audio_stream_detector.has_audio_stream(file_path)

        # Assert
        assert result is True
        mock_ffmpeg_executor.run_ffprobe.assert_called_once()

    def test_has_audio_stream_without_audio(
        self, audio_stream_detector, mock_ffmpeg_executor
    ):
        """Test detection when no audio stream exists."""
        file_path = "/tmp/video_no_audio.mp4"

        with patch("os.path.exists", return_value=True):
            # Mock returns empty stdout (no audio)
            mock_ffmpeg_executor.run_ffprobe.return_value = (0, "", "")

            result = audio_stream_detector.has_audio_stream(file_path)

        assert result is False

    def test_has_audio_stream_ffprobe_fails_fallback(
        self, audio_stream_detector, mock_ffmpeg_executor
    ):
        """Test fallback when ffprobe fails."""
        file_path = "/tmp/video.mp4"

        # Make ffprobe raise exception
        mock_ffmpeg_executor.run_ffprobe.side_effect = Exception("FFprobe error")

        # Mock file exists and size > 10KB
        with (
            patch("os.path.exists", return_value=True),
            patch("os.path.getsize", return_value=15000),
        ):
            result = audio_stream_detector.has_audio_stream(file_path)

        assert result is True  # Fallback: file > 10KB

    def test_has_audio_stream_ffprobe_fails_small_file(
        self, audio_stream_detector, mock_ffmpeg_executor
    ):
        """Test fallback for small file when ffprobe fails."""
        file_path = "/tmp/tiny_video.mp4"

        mock_ffmpeg_executor.run_ffprobe.side_effect = Exception("FFprobe error")

        # Mock file exists and size < 10KB
        with (
            patch("os.path.exists", return_value=True),
            patch("os.path.getsize", return_value=5000),
        ):
            result = audio_stream_detector.has_audio_stream(file_path)

        assert result is False

    def test_has_audio_stream_nonexistent_file(self, audio_stream_detector):
        """Test detection with non-existent file."""
        result = audio_stream_detector.has_audio_stream("/nonexistent/file.mp4")
        assert result is False


class TestAudioInfoService:
    """Tests for AudioInfoService."""

    def test_get_audio_info_success(
        self, audio_info_service, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test successful audio info extraction."""
        file_path = "/tmp/test_audio.mp3"

        mock_file_handler.exists.return_value = True

        # Mock ffprobe response with audio data
        mock_response = {
            "format": {"duration": "120.5"},
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "mp3",
                    "sample_rate": "44100",
                    "channels": "2",
                }
            ],
        }
        mock_ffmpeg_executor.run_ffprobe.return_value = (
            0,
            json.dumps(mock_response),
            "",
        )

        result = audio_info_service.get_audio_info(file_path)

        assert result["duration"] == 120.5
        assert result["codec"] == "mp3"
        assert result["sample_rate"] == "44100"
        assert result["channels"] == "2"

    def test_get_audio_info_no_audio_stream(
        self, audio_info_service, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test audio info when no audio stream present."""
        file_path = "/tmp/video_only.mp4"

        mock_file_handler.exists.return_value = True
        mock_response = {
            "format": {"duration": "60.0"},
            "streams": [{"codec_type": "video"}],  # No audio
        }
        mock_ffmpeg_executor.run_ffprobe.return_value = (
            0,
            json.dumps(mock_response),
            "",
        )

        result = audio_info_service.get_audio_info(file_path)

        assert result["codec"] is None
        assert result["sample_rate"] is None
        assert result["channels"] is None


class TestAudioValidator:
    """Tests for AudioValidator service."""

    def test_validate_valid_audio(
        self, audio_validator, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test validation of good quality audio."""
        file_path = "/tmp/good_audio.wav"

        mock_file_handler.exists.return_value = True

        # Mock ffprobe
        mock_probe = {
            "format": {"duration": "30.0"},
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "wav",
                    "sample_rate": "16000",
                    "channels": "1",
                    "bit_rate": "128000",
                }
            ],
        }
        mock_ffmpeg_executor.run_ffprobe.return_value = (0, json.dumps(mock_probe), "")

        # Mock quality analysis (no issues)
        mock_ffmpeg_executor.run_ffmpeg.return_value = (0, "", "")

        result = audio_validator.validate(file_path)

        assert result["valid"] is True
        assert result["optimal"] is True
        assert len(result["issues"]) == 0
        assert len(result["warnings"]) == 0

    def test_validate_short_audio_issue(
        self, audio_validator, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test validation fails for very short audio."""
        file_path = "/tmp/short_audio.wav"

        mock_file_handler.exists.return_value = True

        mock_probe = {
            "format": {"duration": "0.5"},  # Less than 1 second
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "wav",
                    "sample_rate": "16000",
                    "channels": "1",
                }
            ],
        }
        mock_ffmpeg_executor.run_ffprobe.return_value = (0, json.dumps(mock_probe), "")

        result = audio_validator.validate(file_path)

        assert result["valid"] is False
        assert any("demasiado corto" in issue for issue in result["issues"])


class TestAudioCleaner:
    """Tests for AudioCleaner service."""

    def test_clean_success(self, mock_ffmpeg_executor, mock_file_handler):
        """Test successful audio cleaning."""
        from modules.audio_helper.audio_cleaner import AudioCleaner

        input_path = "/tmp/noisy_audio.mp3"
        temp_id = "test123"
        output_path = "/tmp/test_123.wav"
        fake_wav_data = b"fake cleaned wav data"

        mock_file_handler.exists.return_value = True
        mock_file_handler.get_size.return_value = 1024000
        mock_file_handler.generate_temp_path.return_value = output_path

        # Mock open to simulate reading cleaned output
        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(
            return_value=MagicMock(read=MagicMock(return_value=fake_wav_data))
        )
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        # Create service after mock configuration
        mock_logger = MagicMock()
        audio_cleaner = AudioCleaner(
            mock_ffmpeg_executor, mock_file_handler, mock_logger, timeout=60
        )

        # Act
        with patch("builtins.open", mock_open):
            audio_data, mime_type, filename = audio_cleaner.clean(input_path, temp_id)

        # Assert
        assert audio_data == fake_wav_data
        assert mime_type == "audio/wav"
        assert filename == "cleaned.wav"
        mock_ffmpeg_executor.run_ffmpeg.assert_called_once()

    def test_clean_ffmpeg_failure_returns_original(
        self, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when ffmpeg fails."""
        from modules.audio_helper.audio_cleaner import AudioCleaner

        input_path = "/tmp/bad_audio.mp3"
        temp_id = "test123"
        fake_original_data = b"original audio data"

        mock_file_handler.exists.return_value = True
        # Make ffmpeg fail
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock open to simulate reading original file
        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(
            return_value=MagicMock(read=MagicMock(return_value=fake_original_data))
        )
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        # Create service after mock configuration
        mock_logger = MagicMock()
        audio_cleaner = AudioCleaner(
            mock_ffmpeg_executor, mock_file_handler, mock_logger, timeout=60
        )

        # Act
        with patch("builtins.open", mock_open):
            audio_data, mime_type, filename = audio_cleaner.clean(input_path, temp_id)

        # Assert - should return original
        assert audio_data == fake_original_data
        assert filename == "original.wav"
````

## File: tests/test_audio_routes.py
````python
# tests/test_audio_routes.py
import os
import io
import json
import pytest
from unittest.mock import patch, MagicMock, mock_open
from werkzeug.datastructures import FileStorage


class TestConvertToWav16k:
    """Tests for /audio/convert-to-wav16k endpoint."""

    def test_convert_success(self, client, mock_ffmpeg_executor, mock_file_handler):
        """Test successful conversion to WAV 16kHz."""
        test_data = b"fake audio data"
        fake_wav_data = b"fake wav content"

        # Mock file operations
        mock_file_handler.exists.return_value = True
        output_path = "/tmp/test_123.wav"
        mock_file_handler.generate_temp_path.return_value = output_path

        # Mock open for reading output file in audio_converter module
        m = mock_open(read_data=fake_wav_data)

        with patch("modules.audio_helper.audio_converter.open", m):
            response = client.post(
                "/audio/convert-to-wav16k",
                data={"file": (io.BytesIO(test_data), "test.mp3")},
                content_type="multipart/form-data",
            )

        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"
        assert "attachment" in response.headers.get("Content-Disposition", "")
        m.assert_called_once_with(output_path, "rb")

    def test_convert_file_too_large(self, client):
        """Test rejection of files exceeding 25MB limit."""
        large_size = (25 * 1024 * 1024) + 1
        large_data = b"x" * large_size

        response = client.post(
            "/audio/convert-to-wav16k",
            data={"file": (io.BytesIO(large_data), "large.mp3")},
            content_type="multipart/form-data",
        )

        assert response.status_code == 413
        json_data = response.get_json()
        assert "max_size_mb" in json_data
        assert json_data["max_size_mb"] == 25

    def test_convert_no_file_provided(self, client):
        """Test request without file."""
        response = client.post("/audio/convert-to-wav16k")

        assert response.status_code == 400
        assert "No se envió ningún archivo" in response.get_json()["error"]

    def test_convert_conversion_error(self, client, mock_ffmpeg_executor):
        """Test handling of conversion failure."""
        mock_ffmpeg_executor.run_ffmpeg.side_effect = Exception("FFmpeg error")

        test_data = b"fake audio"
        response = client.post(
            "/audio/convert-to-wav16k",
            data={"file": (io.BytesIO(test_data), "test.mp3")},
            content_type="multipart/form-data",
        )

        assert response.status_code == 500
        assert "FFmpeg error" in response.get_json()["error"]


class TestConvertToMp3:
    """Tests for /audio/convert-to-mp3 endpoint."""

    def test_convert_success(self, client, mock_ffmpeg_executor, mock_file_handler):
        """Test successful conversion to MP3."""
        request_data = {"path": "/tmp/audio.m4a"}

        with patch("os.path.exists", return_value=True):
            response = client.post("/audio/convert-to-mp3", json=request_data)

        assert response.status_code == 200
        json_data = response.get_json()
        assert "output" in json_data
        assert json_data["output"].endswith(".mp3")

    def test_convert_nonexistent_file(self, client):
        """Test conversion with non-existent file."""
        request_data = {"path": "/nonexistent/file.ogg"}

        with patch("os.path.exists", return_value=False):
            response = client.post("/audio/convert-to-mp3", json=request_data)

        assert response.status_code == 404
        assert "no encontrado" in response.get_json()["error"]

    def test_convert_no_path_provided(self, client):
        """Test request without path."""
        response = client.post("/audio/convert-to-mp3", json={})

        assert response.status_code == 400
        assert "Se requiere la ruta" in response.get_json()["error"]

    def test_convert_deletes_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that original file is deleted on successful conversion."""
        request_data = {"path": "/tmp/to_delete.ogg"}

        with patch("os.path.exists", return_value=True):
            response = client.post("/audio/convert-to-mp3", json=request_data)

        # Verify cleanup was called
        assert mock_file_handler.cleanup.called


class TestHasAudioStream:
    """Tests for /audio/has-audio-stream endpoint."""

    def test_has_audio_true(self, client, mock_ffmpeg_executor):
        """Test detection of audio stream."""
        request_data = {"path": "/tmp/video.mp4"}

        # Mock file exists
        with patch("os.path.exists", return_value=True):
            # Mock ffprobe to return audio
            mock_ffmpeg_executor.run_ffprobe.return_value = (0, "audio", "")

            response = client.post("/audio/has-audio-stream", json=request_data)

        assert response.status_code == 200
        assert response.get_json()["has_audio"] is True

    def test_has_audio_false(self, client, mock_ffmpeg_executor):
        """Test when no audio stream exists."""
        request_data = {"path": "/tmp/silent.mp4"}

        with patch("os.path.exists", return_value=True):
            # Mock ffprobe returns empty (no audio)
            mock_ffmpeg_executor.run_ffprobe.return_value = (0, "", "")

            response = client.post("/audio/has-audio-stream", json=request_data)

        assert response.status_code == 200
        assert response.get_json()["has_audio"] is False

    def test_has_audio_invalid_path(self, client):
        """Test with non-existent file."""
        request_data = {"path": "/nonexistent/file.mp4"}

        with patch("os.path.exists", return_value=False):
            response = client.post("/audio/has-audio-stream", json=request_data)

        assert response.status_code == 404

    def test_has_audio_no_path(self, client):
        """Test request without path."""
        response = client.post("/audio/has-audio-stream", json={})

        assert response.status_code == 400
        assert "Se requiere la ruta" in response.get_json()["error"]


class TestAudioInfoEndpoint:
    """Tests for existing /audio/info endpoint (backward compatibility)."""

    def test_info_success(self, client, mock_ffmpeg_executor):
        """Test audio info retrieval."""
        test_data = b"fake audio"

        mock_response = {
            "format": {"duration": "65.3"},
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "aac",
                    "sample_rate": "48000",
                    "channels": "2",
                }
            ],
        }
        mock_ffmpeg_executor.run_ffprobe.return_value = (
            0,
            json.dumps(mock_response),
            "",
        )

        response = client.post(
            "/audio/info",
            data={"file": ("test.m4a", io.BytesIO(test_data))},
            content_type="multipart/form-data",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["duration"] == 65.3
        assert data["codec"] == "aac"
        assert data["sample_rate"] == "48000"
        assert data["channels"] == "2"

    def test_info_no_file(self, client):
        """Test info endpoint without file."""
        response = client.post("/audio/info")
        assert response.status_code == 400


class TestValidateAudioEndpoint:
    """Tests for /audio/validate endpoint."""

    def test_validate_success(self, client, mock_ffmpeg_executor):
        """Test audio validation."""
        test_data = b"fake audio"

        mock_probe = {
            "format": {"duration": "30.0"},
            "streams": [
                {
                    "codec_type": "audio",
                    "codec_name": "mp3",
                    "sample_rate": "44100",
                    "channels": "2",
                    "bit_rate": "128000",
                }
            ],
        }

        def mock_run_ffprobe(cmd, timeout=None):
            if "-show_streams" in cmd:
                return (0, json.dumps(mock_probe), "")
            return (0, "", "")

        mock_ffmpeg_executor.run_ffprobe.side_effect = mock_run_ffprobe
        mock_ffmpeg_executor.run_ffmpeg.return_value = (0, "", "")

        response = client.post(
            "/audio/validate",
            data={"file": ("test.mp3", io.BytesIO(test_data))},
            content_type="multipart/form-data",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert "valid" in data
        assert "optimal" in data
        assert "issues" in data
        assert "warnings" in data
        assert "metadata" in data


class TestCleanAudioEndpoint:
    """Tests for /audio/clean endpoint."""

    def test_clean_success(self, client, mock_ffmpeg_executor, mock_file_handler):
        """Test successful audio cleaning."""
        test_data = b"fake audio"
        fake_wav_data = b"fake cleaned wav"

        # Mock successful ffmpeg
        mock_ffmpeg_executor.run_ffmpeg.return_value = (0, "", "")

        # Mock file operations
        mock_file_handler.exists.return_value = True
        mock_file_handler.get_size.return_value = 1024000
        output_path = "/tmp/test_123.wav"
        mock_file_handler.generate_temp_path.return_value = output_path

        # Mock open for reading output in audio_cleaner module
        m = mock_open(read_data=fake_wav_data)

        with patch("modules.audio_helper.audio_cleaner.open", m):
            response = client.post(
                "/audio/clean",
                data={"file": (io.BytesIO(test_data), "test.mp3")},
                content_type="multipart/form-data",
            )

        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when conversion fails."""
        test_data = b"fake audio"
        fake_original_data = b"original audio data"

        # Mock ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock file exists for input
        mock_file_handler.exists.return_value = True

        # Mock open for reading original in audio_cleaner module
        m = mock_open(read_data=fake_original_data)

        with patch("modules.audio_helper.audio_cleaner.open", m):
            response = client.post(
                "/audio/clean",
                data={"file": (io.BytesIO(test_data), "test.mp3")},
                content_type="multipart/form-data",
            )

        # Should still return 200 with original file
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when conversion fails."""
        test_data = b"fake audio"
        fake_original_data = b"original audio data"

        # Mock ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock file exists for input
        mock_file_handler.exists.return_value = True

        # Mock open for reading original in audio_cleaner module
        m = mock_open(read_data=fake_original_data)

        with patch("modules.audio_helper.audio_cleaner.open", m):
            response = client.post(
                "/audio/clean",
                data={"file": ("test.mp3", io.BytesIO(test_data))},
                content_type="multipart/form-data",
            )

        # Should still return 200 with original file
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when conversion fails."""
        test_data = b"fake audio"
        fake_original_data = b"original audio data"

        # Mock ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock file exists for input
        mock_file_handler.exists.return_value = True

        # Mock open for reading original
        m = mock_open(read_data=fake_original_data)

        with patch("builtins.open", m):
            response = client.post(
                "/audio/clean",
                data={"file": ("test.mp3", io.BytesIO(test_data))},
                content_type="multipart/form-data",
            )

        # Should still return 200 with original file
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when conversion fails."""
        test_data = b"fake audio"
        fake_original_data = b"original audio data"

        # Mock ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock file exists for input
        mock_file_handler.exists.return_value = True

        # Mock open for reading original
        m = mock_open(read_data=fake_original_data)

        with patch("builtins.open", m):
            response = client.post(
                "/audio/clean",
                data={"file": (io.BytesIO(test_data), "test.mp3")},
                content_type="multipart/form-data",
            )

        # Should still return 200 with original file
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original file when conversion fails."""
        test_data = b"fake audio"
        fake_original_data = b"original audio data"

        # Mock ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        # Mock file exists for input
        mock_file_handler.exists.return_value = True

        # Mock open for reading original
        mock_open = MagicMock()
        mock_open.return_value.__enter__ = MagicMock(
            return_value=MagicMock(read=MagicMock(return_value=fake_original_data))
        )
        mock_open.return_value.__exit__ = MagicMock(return_value=False)

        with patch("builtins.open", mock_open):
            response = client.post(
                "/audio/clean",
                data={"file": (io.BytesIO(test_data), "test.mp3")},
                content_type="multipart/form-data",
            )

        # Should still return 200 with original file
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "audio/wav"
        assert response.headers["Content-Type"] == "audio/wav"

    def test_clean_failure_returns_original(
        self, client, mock_ffmpeg_executor, mock_file_handler
    ):
        """Test that clean returns original when conversion fails."""
        test_data = b"fake audio"

        # Simulate ffmpeg failure
        mock_ffmpeg_executor.run_ffmpeg.return_value = (1, "", "FFmpeg error")

        response = client.post(
            "/audio/clean",
            data={"file": (io.BytesIO(test_data), "test.mp3")},
            content_type="multipart/form-data",
        )

        # Should still return 200 with original file
        assert response.status_code == 200
````

## File: .gitignore
````
# Virtual environment
venv_ffmpeg/

# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# Virtual environments
env/
venv/
venv_cine/
ENV/
env.bak/
venv.bak/

# Environment variables
.env
.env.local
.env.dev

.vscode/

# Logs
logs/*
*.log

# Video processing folders
uploads/*
temp/*
outputs/*

# State files
state.json
state_base.json

# Thumbnails (generated dynamically)
thumbnails/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# PocketBase
pb_data/

# K3s
k3s/cine-secret.yaml

.coverage
.coveragerc
htmlcov/

.movie_index_cache.json
````

## File: app.py
````python
#!/usr/bin/env python3
"""
FFmpeg API Service - Ejecuta FFmpeg con GPU y expone endpoints REST
Refactorizado en módulos por funcionalidad
"""
import logging
from src.modules import (
    create_app,
    register_video_routes,
    register_audio_routes,
    get_logger
)

# Inicializar la aplicación
app = create_app()
logger = get_logger()

# Registrar las rutas
register_video_routes(app)
register_audio_routes(app)

if __name__ == '__main__':
    logger.info("🚀 Iniciando FFmpeg API en puerto 8080")
    app.run(host='0.0.0.0', port=8080, debug=False)
````

## File: docker-compose.yml
````yaml
version: '3.8'

services:
  ffmpeg-api:
    build:
      context: ../ffmpeg-cuda
      dockerfile: Dockerfile
    container_name: ffmpeg-api-prod
    restart: unless-stopped
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu, video, compute, utility]
    entrypoint: []
    command: ["python3", "/app/app.py"]
    env_file:
      - .env
    environment:
      - NVIDIA_VISIBLE_DEVICES=all
      - NVIDIA_DRIVER_CAPABILITIES=compute,utility,video
    ports:
      - "8082:8080"
    volumes:
      - /mnt/DATA_2TB/administracion-peliculas/ffmpeg/temp:/shared/temp
      - /mnt/DATA_2TB/administracion-peliculas/ffmpeg/uploads:/shared/uploads
      - /mnt/DATA_2TB/administracion-peliculas/ffmpeg/outputs:/shared/outputs
      - /mnt/DATA_2TB/administracion-peliculas/downloads:/shared/input
      - /tmp/audios:/tmp/audios
      - /tmp/videos:/tmp/videos
      - /tmp/images:/tmp/images
      - /tmp/data:/app/data
      - /tmp/data/cache:/app/data/cache
    networks:
      - cine-network
    healthcheck:
      test: ["CMD", "python3", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s

networks:
  cine-network:
    external: true
````

## File: Dockerfile
````dockerfile
FROM jrottenberg/ffmpeg:6.0-nvidia

# Anular el ENTRYPOINT heredado de la imagen base
ENTRYPOINT []

# Instalar Python y pip
RUN apt-get update && apt-get install -y python3 python3-pip && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

COPY app.py .
COPY src/ ./src/

ENV NVIDIA_VISIBLE_DEVICES=all
ENV NVIDIA_DRIVER_CAPABILITIES=compute,utility,video

EXPOSE 8080

RUN mkdir -p /shared/uploads /shared/outputs /shared/input /tmp/audios /tmp/videos /tmp/images /tmp/data /tmp/data/cache  && \
    chmod -R 777 /shared/uploads /shared/outputs /shared/input /tmp/audios /tmp/videos /tmp/images /tmp/data /tmp/data/cache

# Ejecutar tu API Flask
CMD ["python3", "/app/app.py"]
````

## File: README.md
````markdown
# FFmpeg CUDA API

API REST para procesamiento de video y audio con aceleración GPU mediante FFmpeg y NVIDIA CUDA.

## Requisitos

- Python 3.8+
- FFmpeg con soporte para NVENC (compilación con CUDA)
- NVIDIA GPU con drivers instalados
- Docker (opcional)

## Estructura del Proyecto

```
ffmpeg-cuda/
├── app.py                    # Punto de entrada principal
├── src/
│   └── modules/              # Módulos de la aplicación
│       ├── __init__.py       # Exports públicos
│       ├── config.py         # Configuración de Flask
│       ├── utils.py          # Utilidades generales
│       ├── gpu.py            # Detección de GPU y configuración
│       ├── process_manager.py # Gestión de procesos
│       ├── ffmpeg_runner.py  # Ejecutor de FFmpeg
│       ├── video_routes.py  # Endpoints de video
│       └── audio_routes.py   # Endpoints de audio
├── docker-compose.yml        #Orquestación Docker
├── Dockerfile               # Imagen del contenedor
└── requirements.txt          # Dependencias Python
```

## Módulos

### [`config.py`](src/modules/config.py)

Módulo de configuración de la aplicación Flask. Proporciona:

- [`create_app()`](src/modules/config.py:9) - Crea y configura la aplicación Flask con CORS
- [`get_app()`](src/modules/config.py:31) - Obtiene la instancia global de la aplicación
- [`get_logger()`](src/modules/config.py:39) - Obtiene el logger de la aplicación

### [`utils.py`](src/modules/utils.py)

Utilidades generales para el proyecto:

- [`format_duration(seconds)`](src/modules/utils.py:6) - Formatea segundos a formato `HH:MM:SS`

### [`gpu.py`](src/modules/gpu.py)

Módulo de detección automática de GPU NVIDIA y configuración de presets:

- [`get_gpu_preset_and_level()`](src/modules/gpu.py:10) - Detecta la GPU y devuelve la configuración óptima

**Presets soportados:**

| GPU | Preset | Level | Multipass | Lookahead |
|-----|--------|-------|-----------|-----------|
| Maxwell (9xxM) | p4 | ❌ | none | 16 |
| Pascal (10xx) | p6 | ✅ 4.1 | fullres | 32 |
| Turing/Ampere (20xx-40xx) | p7 | ✅ 4.1 | fullres | 32 |
| Sin GPU | p4 | ❌ | none | 16 |

### [`process_manager.py`](src/modules/process_manager.py)

Gestor de procesos activos con almacenamiento en memoria y persistencia en archivos:

- [`ProcessManager`](src/modules/process_manager.py:12) - Clase principal para gestionar procesos
- [`get_process_manager()`](src/modules/process_manager.py:92) - Obtiene la instancia global del gestor

**Métodos:**
- `get(process_id)` - Obtiene un proceso por su ID
- `set(process_id, data)` - Establece los datos de un proceso
- `update(process_id, status, **kwargs)` - Actualiza el estado del proceso
- `get_from_file(process_id)` - Lee el proceso desde archivo
- `save_to_file(process_id, data)` - Guarda el estado en archivo
- `list_active()` - Lista los procesos activos

### [`ffmpeg_runner.py`](src/modules/ffmpeg_runner.py)

Ejecutor de FFmpeg en segundo plano con cálculo de progreso:

- [`run_ffmpeg(process_id, cmd)`](src/modules/ffmpeg_runner.py:16) - Ejecuta un comando FFmpeg y calcula el progreso

**Funcionalidades:**
- Ejecución en proceso separado (multiprocessing)
- Cálculo de progreso basado en duración total
- Logging en tiempo real
- Persistencia de estado en archivos JSON

### [`video_routes.py`](src/modules/video_routes.py)

Endpoints REST para procesamiento de video:

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/health` | GET | Health check del servicio |
| `/gpu-status` | GET | Verificar disponibilidad de GPU |
| `/optimize` | POST | Iniciar optimización de video con GPU |
| `/status/<process_id>` | GET | Obtener estado de un proceso |
| `/active` | GET | Listar procesos activos |
| `/cancel/<process_id>` | POST | Cancelar un proceso |

**Ejemplo de uso - Optimizar video:**

```bash
curl -X POST http://localhost:8080/optimize \
  -H "Content-Type: application/json" \
  -d '{"input": "/path/to/video.mkv", "output": "/path/to/output.mkv"}'
```

**Parámetros de optimización:**
- Codec de video: `h264_nvenc` (NVIDIA Encoder)
- Preset: Automático según GPU detectada
- Bitrate: 1800k (variable)
- Audio: AAC 128k, 48kHz, estéreo

### [`audio_routes.py`](src/modules/audio_routes.py)

Endpoints REST para procesamiento de audio:

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/audio/info` | POST | Obtener metadata del audio |
| `/audio/convert` | POST | Convertir audio (WAV/MP3) |
| `/audio/clean` | POST | Limpiar audio (normalizar, convertir) |
| `/audio/validate` | POST | Validar audio para transcripción |
| `/audio/validate-by-path` | POST | Validar audio por ruta de archivo |

**Endpoints detallados:**

#### `/audio/info`
Obtiene metadata del archivo de audio.

```bash
curl -X POST http://localhost:8080/audio/info \
  -F "file=@audio.mp3"
```

**Respuesta:**
```json
{
  "duration": 180.5,
  "codec": "mp3",
  "sample_rate": 44100,
  "channels": 2
}
```

#### `/audio/convert`
Convierte audio a formato especificado (WAV o MP3).

```bash
curl -X POST http://localhost:8080/audio/convert \
  -F "file=@audio.mp3" \
  -F "format=wav"
```

#### `/audio/clean`
Limpia el audio: normaliza volumen y convierte a formato estándar (WAV 16kHz mono).

```bash
curl -X POST http://localhost:8080/audio/clean \
  -F "file=@audio.mp3"
```

#### `/audio/validate`
Valida si un archivo de audio es aptopara transcripción. Analiza:
- Duración
- Frecuencia de muestreo
- Canales
- Bitrate
- Volumen (mean/max)
- Silencio detected
- Presencia de voz

```bash
curl -X POST http://localhost:8080/audio/validate \
  -F "file=@audio.mp3"
```

**Respuesta:**
```json
{
  "valid": true,
  "optimal": false,
  "issues": [],
  "warnings": ["Frecuencia baja, se recomienda 16kHz"],
  "recommendations": ["Convertir a 16kHz"],
  "metadata": {
    "duration_seconds": 120.5,
    "duration_formatted": "02:00",
    "codec": "mp3",
    "sample_rate_hz": 44100,
    "channels": 2,
    "bitrate_kbps": 192,
    "mean_volume_db": -18.5,
    "max_volume_db": -3.2,
    "silence_duration_seconds": 5.2,
    "silence_percentage": 4.3,
    "has_voice": true
  },
  "suggested_conversion": {
    "needs_conversion": true,
    "target_format": "wav",
    "target_sample_rate": 16000,
    "target_channels": 1,
    "command": "ffmpeg -i input.wav -ac 1 -ar 16000 output.wav"
  }
}
```

## Uso Local

```bash
# Instalación de dependencias
pip install -r requirements.txt

# Ejecución
python app.py
```

El servicio estará disponible en `http://localhost:8080`

## Uso con Docker

```bash
# Build y ejecución
docker-compose up --build

# O单独
docker build -t ffmpeg-cuda .
docker run -p 8080:8080 --gpus all ffmpeg-cuda
```

## Variables de Entorno

No se requieren variables de entorno obligatorias. La aplicación detecta automáticamente la GPU disponible.

## Licencia

MIT
````

## File: requirements.txt
````
flask==2.3.3
flask-cors==4.0.1
requests==2.31.0
psycopg2-binary==2.9.9
SQLAlchemy==2.0.23
Flask-SQLAlchemy==3.1.1
python-dotenv==1.0.0
````
