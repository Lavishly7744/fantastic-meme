# Fake Banking Network - Merchant Admin Dashboard

## Overview
This project simulates a complete fake financial clearing network including card authorization, settlement, ACH transfers, and merchant reporting. The main frontend is a Merchant Admin Dashboard that provides a unified view of all financial transactions.

## Project Architecture
- **Main Frontend**: Flask-based Merchant Admin Dashboard (`fake_merchant_admin/app.py`)
- **Data Storage**: JSON files for transaction data simulation
- **Port Configuration**: Frontend runs on port 5000 for Replit compatibility
- **Authentication**: Simple session-based login (accepts any credentials for demo purposes)

## Current Setup
- **Language**: Python 3.11
- **Framework**: Flask 3.1.0 with Bootstrap 5.3.0 frontend
- **Data Files**: 
  - `amex_cards.json` - Card transactions and account information
  - `settlement_batches.json` - Captured payment batches
  - `ach_webhook_log.json` - ACH settlement records
  - `fake_bank_transfers.json` - Wire transfer logs

## Recent Changes (2025-09-20)
- Configured main application to run on port 5000 with 0.0.0.0 host binding
- Created missing JSON data files with sample transaction data
- Fixed file path references in merchant admin app to access parent directory data
- Set up deployment configuration for autoscale targeting
- Established workflow for continuous development server

## Deployment Configuration
- **Target**: Autoscale (stateless web application)
- **Command**: `python fake_merchant_admin/app.py`
- **Port**: 5000 (required for Replit environment)

## Features
- **Login Portal**: Session-based authentication
- **Dashboard Views**: Recent charges, captured batches, ACH settlements, wire transfers
- **Search Functionality**: Search across all transaction types
- **Responsive Design**: Bootstrap-based responsive interface

## Development Notes
- The application uses Flask's development server (suitable for development/demo)
- All transaction data is simulated via JSON files
- Authentication is simplified for demonstration purposes
- Ready for deployment to Replit's autoscale platform