#!/bin/bash
# Reality Engine Analyzer Launcher
# Usage: ./run_analyzer.sh <audio_file>

if [ -z "$1" ]; then
    echo "Usage: ./run_analyzer.sh <path_to_audio_file>"
    exit 1
fi

export PYTHONPATH=$PYTHONPATH:.
./venv/bin/python3 src/analysis/core.py "$1"
