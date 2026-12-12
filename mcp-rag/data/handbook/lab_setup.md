# Lab Environment Setup

## Required software

- Python 3.10 or newer.
- Docker Desktop (or Docker Engine on Linux).
- Git 2.40 or newer.
- Node.js 20 or newer, only for the MCP Inspector.

## Python virtual environment

Create one virtual environment per project:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Never install course packages globally with sudo pip.

## Common problems

If `pip install` fails with "externally-managed-environment", you forgot to activate the virtual environment.
If Docker says "permission denied", add your user to the docker group and log in again.
