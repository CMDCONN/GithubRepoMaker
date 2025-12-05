#!/bin/bash
echo "Installing/updating Flet..."
pip3 install -q flet
echo ""
echo "Starting GitHub Repository Creator..."
python3 github_repo_creator.py

