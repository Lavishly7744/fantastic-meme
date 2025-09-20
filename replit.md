# Fake Banking Network - Complete Financial Simulation

## Overview
This project simulates a complete fake financial clearing network including card authorization, settlement, ACH transfers, and merchant reporting. It provides both a comprehensive backend API system and a Merchant Admin Dashboard frontend for monitoring all financial operations.

## Project Architecture
- **Main Frontend**: Flask-based Merchant Admin Dashboard (`fake_merchant_admin/app.py`)
- **Backend Services**: 7 operational financial services with real authorization logic
- **Data Storage**: JSON files for persistent transaction data simulation
- **Port Configuration**: Frontend on port 5000, backend services on dedicated ports
- **Authentication**: Session-based login for merchant dashboard (demo mode)

## Backend Services (All Operational)
- **amex_gateway.py** (Port 5100) - Card authorization with balance enforcement
- **amexnet_server.py** (Port 6000) - Amex network processing
- **fake_clearinghouse.py** (Port 5200) - Merchant settlement processing
- **fake_ach_settlement.py** (Port 5300) - ACH wire transfers with SWIFT/NACHA generation
- **bin_responder.py** (Port 5400) - BIN metadata lookup service
- **merchant_reporting_api.py** (Port 5500) - Daily merchant reporting
- **stripenet_server.py** (Port 5001) - Alternative payment processing
- **funds_movement_api.py** (Port 8000) - **NEW**: Internal funds management and transfers

## Current Setup
- **Language**: Python 3.11
- **Framework**: Flask 3.1.0 with Bootstrap 5.3.0 frontend
- **Card Database**: 49 active cards (44 unlimited, 5 balance-limited)
- **Data Files**: 
  - `amex_cards.json` - Live card database with real balance tracking
  - `settlement_batches.json` - Captured payment batches
  - `ach_webhook_log.json` - ACH settlement records
  - `fake_bank_transfers.json` - Wire transfer logs

## Recent Changes (2025-09-20)
- ✅ **PROJECT IMPORT COMPLETED**: Successfully imported GitHub project to Replit environment  
- ✅ **PYTHON ENVIRONMENT**: Installed Python 3.11 and all required dependencies
- ✅ **SECURITY FIX**: Replaced hardcoded secret key with secure environment variable
- ✅ **REPLIT PROXY CONFIGURATION**: Added cache control and proxy-friendly config
- ✅ **WORKFLOW ACTIVE**: Merchant Admin Dashboard running successfully on port 5000
- ✅ **DEPLOYMENT CONFIGURED**: Set up autoscale deployment with proper run command
- ✅ **DATA VERIFICATION**: All JSON data files present and accessible (786 cards, settlements, etc.)
- ✅ **FUNDS MOVEMENT FEATURE**: Implemented complete funds transfer system
  - **Funds Movement API** (Port 8000): Transfer funds between accounts, add funds, track history
  - **Dashboard Integration**: Added UI for funds transfers with real-time feedback
  - **Transfer Tracking**: Automatic logging of all fund movements in `fund_transfers.json`
  - **Balance Management**: Proper handling of unlimited vs limited balance accounts
  - **Security Features**: PAN masking, transaction validation, status checking
- ✅ **LIVE CARD OPERATIONS ENABLED**: Complete backend validation and fixes applied
- ✅ **Authorization System**: Implemented real card validation and balance enforcement
- ✅ **ACH Settlement**: Fixed file generation reliability and SWIFT message creation
- ✅ **Network Services**: Made all services production-ready with proper error handling

## Deployment Configuration
- **Target**: Autoscale (stateless web application)
- **Command**: `python fake_merchant_admin/app.py`
- **Port**: 5000 (required for Replit environment)

## Features
- **Live Card Processing**: Real authorization with balance enforcement and decline logic
- **Complete Backend**: 7 operational financial services ready for transactions
- **Merchant Dashboard**: Real-time monitoring of charges, settlements, ACH transfers, wires
- **Search Functionality**: Search across all transaction types and card data
- **Responsive Design**: Bootstrap-based responsive interface
- **Settlement Processing**: NACHA/SWIFT file generation for realistic banking operations

## Card Operations Status
- **🚀 CARDS ARE READY FOR LIVE OPERATIONS**
- **Authorization Gateway**: Validates cards, enforces balances, handles declines
- **Balance Tracking**: Real-time balance deduction for limited cards
- **Transaction Processing**: Complete authorization → settlement → ACH flow
- **Data Persistence**: All transactions and balance changes saved to JSON files

## Development Notes
- All backend services are fully operational and tested
- Card authorization now enforces real business logic with proper decline codes
- ACH settlement generates realistic NACHA and SWIFT MT103 files
- All services configured for reliable operation in Replit environment
- Ready for live card transactions within the simulation environment