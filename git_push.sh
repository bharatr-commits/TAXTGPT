#!/bin/bash
# Git setup and push script for TaxGPT Assignment

echo "=========================================="
echo "TaxGPT Assignment - Git Setup & Push"
echo "=========================================="
echo ""

# GitHub credentials
GITHUB_USERNAME="bharatr-commits"
GITHUB_PASSWORD="Bharath@5525"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "[1/6] Initializing Git repository..."
    git init
    echo "Git repository initialized"
else
    echo "[1/6] Git repository already initialized"
fi

# Configure git user
echo ""
echo "[2/6] Configuring Git user..."
git config user.name "Bharath R"
git config user.email "bharatr.commits@gmail.com"
echo "Git user configured"

# Add all files
echo ""
echo "[3/6] Adding files to Git..."
git add .
echo "Files added"

# Commit
echo ""
echo "[4/6] Committing changes..."
git commit -m "TaxGPT Backend Engineer Assignment - Complete Implementation

Features:
- Vector-based semantic search using FAISS
- Graph-based relationship search using NetworkX
- SQL queries for structured data (SQLite)
- Hybrid search combining all three approaches
- FastAPI REST API with /search and /answer endpoints
- Comprehensive documentation and test suite

Assignment Requirements Met:
- Ingest and process CSV, PDF, PPT datasets
- Semantic search across all data sources
- Combine vector-based AND graph-based approaches
- Working demo with clean, documented code

Tech Stack:
- Backend: FastAPI, Python 3.11
- Vector DB: FAISS (3 indexes)
- Graph: NetworkX (knowledge graph)
- SQL: SQLite (5,000 records)
- Embeddings: Sentence Transformers
- Document Processing: PyPDF2, pdfplumber

Author: Bharath R
Date: February 26, 2026"

echo "Changes committed"

# Create GitHub repo (you'll need to do this manually)
echo ""
echo "[5/6] GitHub Repository Setup"
echo "---------------------------------------"
echo "Please create a PRIVATE repository on GitHub:"
echo "1. Go to: https://github.com/new"
echo "2. Repository name: taxgpt-assignment"
echo "3. Description: TaxGPT Backend Engineer Assignment"
echo "4. Privacy: PRIVATE"
echo "5. Do NOT initialize with README"
echo ""
read -p "Press ENTER after creating the repository..."

# Add remote and push
echo ""
echo "[6/6] Pushing to GitHub..."
echo "Enter your repository name (e.g., taxgpt-assignment):"
read REPO_NAME

git branch -M main
git remote add origin "https://${GITHUB_USERNAME}:${GITHUB_PASSWORD}@github.com/${GITHUB_USERNAME}/${REPO_NAME}.git"
git push -u origin main

echo ""
echo "=========================================="
echo "SUCCESS! Code pushed to GitHub"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Invite collaborator: BE.assignment@taxgpt.com"
echo "   Go to: https://github.com/${GITHUB_USERNAME}/${REPO_NAME}/settings/access"
echo "   Click 'Add people' and enter: BE.assignment@taxgpt.com"
echo ""
echo "2. Send submission email to: BE.assignment@taxgpt.com"
echo "   Subject: TaxGPT Backend Engineer Assignment - Bharath R"
echo "   Body:"
echo "   ---"
echo "   Hi,"
echo ""
echo "   Please find my TaxGPT Backend Engineer assignment submission:"
echo ""
echo "   GitHub Repository: https://github.com/${GITHUB_USERNAME}/${REPO_NAME}"
echo "   Name: Bharath R"
echo "   LinkedIn: [Your LinkedIn URL]"
echo ""
echo "   The implementation includes:"
echo "   - Hybrid vector + graph search system"
echo "   - FastAPI REST API"
echo "   - Complete documentation"
echo "   - Test suite"
echo ""
echo "   All assignment requirements have been met."
echo ""
echo "   Best regards,"
echo "   Bharath R"
echo "   ---"
echo ""
echo "=========================================="
