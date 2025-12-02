#!/bin/bash

echo "🚀 Starting Change Management System..."
echo "=================================="

# Activate virtual environment
source ../change_management_env/bin/activate

# Check if migrations are needed
echo "📋 Checking for pending migrations..."
python manage.py makemigrations --check --dry-run

# Start the development server
echo "🌐 Starting Django development server..."
echo "📍 Access the application at: http://localhost:8000"
echo "🔧 Admin panel at: http://localhost:8000/admin"
echo ""
echo "Default login credentials:"
echo "  Admin: admin / admin123"
echo "  Approver1: approver1 / pass123"
echo "  Approver2: approver2 / pass123"
echo "  Requester: requester / pass123"
echo ""
echo "Press Ctrl+C to stop the server"
echo "=================================="

python manage.py runserver 0.0.0.0:8000
