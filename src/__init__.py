#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Package de reconnaissance faciale Cerdo.

Author: Hopper Cerly
Date: 2025-09-27
"""

__version__ = "1.0.0"
__author__ = "Hopper Cerly"
__description__ = "Application de reconnaissance faciale pour Windows 11"

from .face_detector import FaceDetector
from .face_recognizer import FaceRecognizer
from .utils import (
    setup_logging,
    create_directories,
    validate_image_file,
    get_system_info,
    print_system_info
)

__all__ = [
    'FaceDetector',
    'FaceRecognizer',
    'setup_logging',
    'create_directories',
    'validate_image_file',
    'get_system_info',
    'print_system_info'
]