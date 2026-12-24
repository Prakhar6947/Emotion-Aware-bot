# Changelog

All notable changes to this project will be documented in this file.

## [Unreleased]
- Added MIT `LICENSE`, `backend/.env.example`, and `CHANGELOG.md`.
- Removed hardcoded fallback `JWT_SECRET_KEY` and hardcoded LAN bridge IP defaults in favor of environment variables (`JWT_SECRET_KEY`, `BRIDGE_URL`).
- Added unit tests for JWT token creation/validation (`backend/tests/test_jwt_handler.py`) and GitHub Actions CI workflow (`.github/workflows/ci.yml`).

## [0.1.0] - 2026-12-16
- Initial upload of FastAPI backend, emotion detection & fusion pipeline, ChromaDB memory store, React 19 frontend, and Unreal Engine / ROS2 bridge documentation.
