#!/bin/bash
# ASVS Quick Start (Linux/Mac)
set -e

echo "ASVS — Autonomous Startup Venture Studio"
echo "=========================================="

# Check .env
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env — add your GROQ_API_KEY (free: console.groq.com)"
    exit 1
fi

# Backend setup
echo "Installing backend..."
cd backend && pip install -r requirements.txt && cd ..

# Frontend setup
echo "Installing frontend..."
cd frontend && npm install && cd ..

# Start both
echo "Starting servers..."
cd backend && uvicorn main:app --reload --port 8000 &
cd frontend && npm run dev &

echo "Backend:  http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo "Docs:     http://localhost:8000/docs"
wait
