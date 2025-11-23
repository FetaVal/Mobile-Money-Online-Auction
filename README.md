# AuctionHub - Online Auction System with Mobile Money Integration

**Final Year Project - Bachelor of Science in Computer Science**  
**Student:** Feta V Joshua (Roll No. 011230391)  
**Institution:** International Business Science and Technology University (ISBAT), Kampala, Uganda  
**Supervisor:** Eng. Kibwika N Bashir  
**Development Period:** September 27 - November 17, 2025

---

## 🎯 Project Overview

AuctionHub is a comprehensive Django-based online auction platform designed specifically for Uganda's digital economy. The system integrates mobile money payments (MTN Mobile Money, Airtel Money), USSD/SMS support for offline access, AI-powered fraud detection, and blockchain-inspired transaction logging to address real-world challenges in financial inclusion and trust-building.

**Live Demo:** [Coming Soon - Deployment in Progress]

---

## ✨ Key Features

### 🛒 **Core Auction Platform**
- Real-time bidding with WebSocket updates
- Category-based item browsing and advanced search
- Multi-image product galleries
- "Buy Now" option alongside traditional bidding
- Shopping cart functionality
- Review and rating system

### 💰 **Payment Integration**
- **Mobile Money:** MTN Mobile Money, Airtel Money (via Flutterwave API)
- **International:** Stripe, PayPal
- **Digital Wallet:** Integrated wallet for instant bidding
- Multi-currency support (UGX, USD, EUR)
- 5% platform transaction fee

### 📱 **USSD/SMS Support**
- Offline bidding via USSD (*354# for MTN, *789# for Airtel)
- USSD item listing and management
- SMS notifications for bid confirmations
- Feature phone accessibility

### 🔒 **Security & Trust**
- **AI-Powered Fraud Detection:** 15 detection algorithms including:
  - Rapid bidding pattern analysis
  - New account restrictions for high-value items
  - Round-number bid detection
  - IP/device fingerprinting
  - Behavioral anomaly detection
- **Blockchain-Inspired Logging:** SHA-256 hash-chained transaction logs
- **KYC Verification:** Admin-approved seller verification system
- **Two-Factor Authentication:** Enhanced account security

### 👥 **Three-Tier User System**
1. **Buyers:** Browse, bid, purchase, review
2. **Verified Sellers:** Admin-approved sellers with KYC badges
3. **Administrators:** Platform management, fraud monitoring, analytics

### 📊 **Admin Dashboard**
- User and seller management
- Revenue tracking and analytics
- Payment monitoring and reconciliation
- Fraud alert review and resolution
- Content moderation tools

---

## 🛠️ Technology Stack

### **Backend**
- **Framework:** Django 5.2.8
- **Database:** SQLite (development), MySQL (production)
- **Real-time:** Django Channels, Daphne ASGI server, Redis
- **AI/ML:** OpenAI API (chatbot, fraud detection)

### **Frontend**
- Django Templates with Bootstrap 4
- WebSocket client for real-time updates
- Responsive mobile-first design
- WCAG AA accessibility standards

### **Payment Gateways**
- Flutterwave (Mobile Money)
- Stripe (International cards)
- PayPal

### **Security**
- PBKDF2 password hashing
- SHA-256 transaction integrity
- CSRF protection
- Secure session management

### **Development & CI/CD**
- Git version control with GitHub
- GitHub Actions CI/CD pipeline
- Docker Compose production stack
- Pytest (66 comprehensive tests)

---

## 📋 Installation & Setup

### **🪟 Windows Users - READ THIS FIRST!**

**If you're on Windows 10/11, HP EliteBook, or any Windows laptop:**

👉 **Follow the detailed guide:** [WINDOWS_INSTALLATION_GUIDE.md](./WINDOWS_INSTALLATION_GUIDE.md)

This guide covers:
- Redis installation for Windows (3 options: Docker, Memurai, WSL2)
- Common Windows errors and fixes
- Step-by-step PowerShell commands
- Troubleshooting HTTPS/SSL errors

---

### **Prerequisites**
- Python 3.11+
- Redis server (optional - see simplified setup below)
- MySQL (for production only)

### **Quick Start (Linux/Mac)**

1. **Clone the repository**
```bash
git clone https://github.com/FetaVal/Mobile-Money-Online-Auction-System.git
cd Mobile-Money-Online-Auction-System
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your API keys (optional for testing):
# - OPENAI_API_KEY
# - FLUTTERWAVE_SECRET_KEY
# - STRIPE_SECRET_KEY
# - PAYPAL_CLIENT_ID
```

5. **Database setup**
```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **Run development server**

**Option A: With Redis (Full Features)**
```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Django with Channels
daphne -b 0.0.0.0 -p 8000 auction_system.asgi:application
```

**Option B: Without Redis (Simplified)**
```bash
# Standard Django development server (no real-time features)
python manage.py runserver 0.0.0.0:8000
```

7. **Access the platform**
- Main site: **http://127.0.0.1:8000** (NOT https://)
- Admin panel: **http://127.0.0.1:8000/admin**

⚠️ **Important:** Always use `http://` not `https://` when accessing localhost!

---

## 🗂️ Project Structure

```
Mobile-Money-Online-Auction-System/
├── auction_system/          # Django project settings
├── auctions/                # Main auction app (models, views, templates)
├── users/                   # User authentication & profiles
├── payments/                # Payment gateway integrations
├── chatbot/                 # AI chatbot functionality
├── static/                  # CSS, JS, images
├── templates/               # HTML templates
├── db.sqlite3              # Development database
├── manage.py               # Django management script
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

---

## 🧪 Testing

The project includes 66 comprehensive tests covering:
- Authentication and authorization
- Bidding engine logic and race conditions
- Payment processing workflows
- Fraud detection algorithms
- USSD session management
- WebSocket real-time updates

**Run tests:**
```bash
pytest
```

**Test Coverage:**
- Unit tests: Core functionality
- Integration tests: Payment flows, WebSocket connections
- User Acceptance Testing: 15 participants, 82.4 SUS score

---

## 📊 Performance Metrics

Based on User Acceptance Testing (November 2025):

- **Payment Success Rate:** 99.2%
- **System Usability Score (SUS):** 82.4 (Grade A)
- **Fraud Detection Accuracy:** 94%
- **Concurrent User Support:** 100+ users tested
- **Response Time:** <2 seconds average
- **Mobile Responsiveness:** 100% (all devices)

---

## 🔐 Security Features

1. **Input Validation:** All user inputs sanitized against XSS/SQL injection
2. **CSRF Protection:** Django's built-in CSRF middleware
3. **Secure Payment Processing:** PCI-DSS compliant via Flutterwave/Stripe
4. **Session Management:** HTTP-only cookies, secure flags in production
5. **Rate Limiting:** API endpoint protection against abuse
6. **Fraud Detection:** 15+ algorithms monitoring transactions
7. **Transaction Integrity:** SHA-256 hash chains prevent tampering

---

## 📱 USSD Access

**MTN Mobile Money Users:**
- Dial `*354#`
- Select "Auction Platform"
- Enter PIN
- Browse auctions, place bids, manage listings

**Airtel Money Users:**
- Dial `*789#`
- Follow similar menu structure

**Note:** USSD functionality currently operates as a simulator; live telco integration requires shortcode allocation.

---

## 🚀 Deployment

The platform supports deployment via:
- **AWS EC2:** Production deployment with scalable infrastructure
- **Docker:** `docker-compose.yml` included for containerized deployment
- **Traditional hosting:** WSGI/ASGI server configuration for any VPS provider

**Production Checklist:**
- [ ] Set `DEBUG = False` in settings
- [ ] Configure allowed hosts
- [ ] Set up MySQL database
- [ ] Configure Redis for production
- [ ] Set secure environment variables
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure payment gateway production keys

---

## 📖 Documentation

- **Project Report:** `FINAL_PROJECT_REPORT.md` (45,811 words, 70 citations)
- **Defense Presentation:** `DEFENSE_PRESENTATION_SLIDES.md`
- **Demo Script:** `DEMO_VIDEO_SCRIPT.md`
- **Q&A Preparation:** `DEFENSE_QA_PREPARATION.md`
- **Threat Model:** `THREAT_MODEL.md`
- **Testing Guide:** `TESTING_FRAUD_DETECTION.md`

---

## 🎓 Academic Context

This project was developed as a final year capstone project for the Bachelor of Science in Computer Science program at ISBAT University. The research addresses Uganda's digital divide and financial inclusion challenges through innovative integration of:

1. **Local Payment Methods:** Mobile money dominance over cards
2. **Offline Access:** USSD/SMS for feature phone users
3. **Trust Mechanisms:** KYC verification, fraud detection, blockchain-inspired transparency
4. **Localized UX:** Mobile-first design optimized for 3G networks

**Key Research Questions Answered:**
- RQ1: Django's scalability for real-time auction platforms
- RQ2: Mobile money integration best practices
- RQ3: USSD feasibility for offline auction participation
- RQ4: Rule-based fraud detection effectiveness
- RQ5: WebSocket architecture for concurrent bidding
- RQ6: Blockchain-inspired transparency without full blockchain overhead
- RQ7: Multi-faceted trust-building in low-trust environments

---

## 🤝 Contributing

This is an academic project submitted for evaluation. After successful defense (December 5, 2025), the project may be opened for community contributions.

---

## 📧 Contact

**Developer:** Feta V Joshua  
**Email:** [Your Email]  
**Institution:** International Business Science and Technology University (ISBAT)  
**Supervisor:** Eng. Kibwika N Bashir  

---

## 📄 License

This project is submitted as academic work for ISBAT University. All rights reserved pending graduation and final evaluation.

---

## 🙏 Acknowledgments

- **Eng. Kibwika N Bashir** - Project supervisor and technical guidance
- **ISBAT University Faculty** - Academic support and resources
- **User Acceptance Testing Participants** - 15 volunteers providing valuable feedback
- **Payment Gateway Partners** - Flutterwave, Stripe, PayPal for sandbox access
- **Open Source Community** - Django, Redis, Bootstrap, and supporting libraries

---

**Built with ❤️ for Uganda's digital economy**

*"Bridging the digital divide through innovative e-commerce solutions that combine global best practices with local payment infrastructure."*

---

**Project Status:** ✅ Completed (Nov 17, 2025) | 🎯 Lecturer Inspection (Nov 20, 2025) | 🎓 Final Defense (Dec 5, 2025)
