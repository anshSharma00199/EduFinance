> **Earlier design reference.** Some examples and targets differ from current behavior. See the [running instructions and API units](../README.md) and [verification record](../VERIFICATION.md). For current payloads, use the development API at /docs.

# Privacy & Security Documentation

## Data Privacy

### Data Collection

#### What We Collect
| Data Type | Purpose | Retention |
|-----------|---------|-----------|
| Anonymous financial inputs | Calculate education costs, loan comparisons, ROI | Session only (not stored) |
| Generated financial plans | Enable multi-step planner workflow | 30 days (anonymous token) |
| Generated reports | Provide downloadable PDF | Until downloaded + 7 days |
| Usage analytics (optional) | Improve product | Aggregated, no PII |

#### What We DON'T Collect
- **Personal Identifiable Information (PII)**: No names, emails, phone numbers, addresses
- **Authentication credentials**: No login system in MVP
- **Financial account details**: No bank accounts, credit cards, loan applications
- **Government IDs**: No PAN, Aadhaar, passport numbers
- **Contact information**: No email, phone for marketing

### Data Processing

#### Financial Calculations
- All calculations performed server-side
- Inputs processed in memory, not logged
- Results returned via HTTPS
- No persistent storage of calculation inputs by default

#### Financial Plans (Optional Persistence)
- Identified by cryptographically secure random token (64 chars)
- No link to real-world identity
- Auto-expires after 30 days
- User can delete at any time

#### PDF Reports
- Generated on-demand from calculation results
- Stored in secure object storage (S3/R2/local)
- Accessible via signed URL (1-hour expiry)
- Auto-deleted after 7 days or on user request

### Data Sharing

#### We Do NOT Share Data With:
- Third-party advertisers
- Lenders or financial institutions
- Educational institutions
- Government agencies (unless legally compelled)
- Data brokers

#### Service Providers (Processors)
| Provider | Purpose | Data Shared |
|----------|---------|-------------|
| Database (PostgreSQL) | Store financial plans, reports | Anonymous financial data only |
| Object Storage (S3/R2) | Store generated PDFs | Generated reports only |
| Hosting (Vercel/Render) | Application hosting | No direct data access |

#### Legal Disclosure
Data may be disclosed if required by law, court order, or to protect rights/safety. We will notify users unless legally prohibited.

---

## Data Subject Rights

Under applicable privacy laws (GDPR, India DPDP), you have the right to:

| Right | Implementation |
|-------|----------------|
| **Access** | View all data associated with your anonymous token |
| **Rectification** | Not applicable (no persistent PII) |
| **Erasure** | Delete financial plan/report via UI or contact us |
| **Portability** | Export financial plan as JSON |
| **Restriction** | Stop processing by deleting plan |
| **Objection** | Opt out of analytics |

**To exercise rights**: Use the "Delete My Data" option in the planner or contact privacy@edufinance.ai

---

## Data Security

### Encryption

| State | Implementation |
|-------|----------------|
| **In Transit** | TLS 1.2+ (HTTPS everywhere), HSTS enabled |
| **At Rest (Database)** | AES-256 (managed service encryption) |
| **At Rest (Reports)** | AES-256 (S3/R2 server-side encryption) |
| **Secrets** | Environment variables, never in code |

### Network Security

| Control | Implementation |
|---------|----------------|
| **HTTPS Enforcement** | HSTS, automatic HTTP→HTTPS redirect |
| **CORS** | Restricted to production frontend domain |
| **Rate Limiting** | Per-endpoint limits (30 req/min calculations) |
| **DDoS Protection** | Platform-level (Vercel/Render) |
| **Security Headers** | CSP, HSTS, X-Frame-Options, X-Content-Type-Options |

### Application Security

| Control | Implementation |
|---------|----------------|
| **Input Validation** | Pydantic v2 on all API inputs |
| **Output Encoding** | Automatic (React/JSON) |
| **SQL Injection Prevention** | SQLAlchemy ORM (parameterized queries) |
| **XSS Prevention** | React auto-escaping, no dangerouslySetInnerHTML |
| **CSRF Protection** | Not applicable (stateless API, no sessions) |
| **Dependency Scanning** | `pip-audit`, `npm audit` in CI |
| **Secrets Management** | Environment variables only, `.env` in `.gitignore` |

### Financial Data Integrity

| Control | Implementation |
|---------|----------------|
| **Decimal Arithmetic** | Python `Decimal` for all monetary math |
| **Immutable Loan Terms** | Versioned with effective dates |
| **Audit Trail** | Source records for all financial data |
| **Calculation Versioning** | Engine version in every result |
| **Reproducibility** | Deterministic functions, no randomness |

---

## Compliance

### Regulations

| Regulation | Applicability | Status |
|-----------|---------------|--------|
| **GDPR** | EU users | Compliant (no PII, lawful basis: legitimate interest) |
| **India DPDP Act 2023** | Indian users | Compliant (no PII, consent not required for anonymous) |
| **PCI DSS** | Payment processing | N/A (no payments) |
| **SOX** | Financial reporting | N/A (not public company) |
| **RBI Guidelines** | Indian financial data | Referential (loan terms from RBI-regulated entities) |

### Financial Regulations (India)
- Loan terms sourced from RBI-regulated entities (banks/NBFCs)
- Interest rate ranges reflect current MCLR/RLLR framework
- Processing fees include GST as per current rates
- Moratorium periods per RBI education loan guidelines
- No lending, broking, or advisory activity performed

---

## Incident Response

### Security Incident Classification

| Severity | Definition | Response Time |
|----------|------------|---------------|
| **Critical** | Active breach, PII exposed, financial data compromised | < 1 hour |
| **High** | Vulnerability exploited, unauthorized access | < 4 hours |
| **Medium** | Vulnerability identified, no exploitation | < 24 hours |
| **Low** | Security hygiene issue, no immediate risk | < 7 days |

### Response Process
1. **Detect** → Monitoring alerts, user reports, security scans
2. **Assess** → Classify severity, determine scope
3. **Contain** → Isolate affected systems, revoke tokens
4. **Eradicate** → Patch vulnerability, remove threat
5. **Recover** → Restore services, verify integrity
6. **Post-Incident** → Root cause analysis, improve defenses

### Notification
- **Users**: Within 72 hours if PII affected (GDPR Art. 33)
- **Authorities**: As required by law (GDPR Art. 33, DPDP)
- **Stakeholders**: Internal team, platform providers

---

## Vulnerability Management

### Secure Development Lifecycle
1. **Threat Modeling** → Design phase
2. **Code Review** → Mandatory PR reviews
3. **Static Analysis** → `ruff`, `mypy`, `npm audit` in CI
4. **Dependency Scanning** → `pip-audit`, `npm audit` weekly
5. **Penetration Testing** → Annual (planned)

### Vulnerability Disclosure
- **Responsible Disclosure**: security@edufinance.ai
- **Response**: Acknowledgment within 48 hours
- **Coordination**: Work with researcher on fix timeline
- **Credit**: Public acknowledgment (if desired)

### Known Vulnerability Mitigations
| Vulnerability | Mitigation |
|---------------|------------|
| SQL Injection | SQLAlchemy ORM only |
| XSS | React auto-escaping |
| CSRF | Stateless API |
| SSRF | No outbound requests from user input |
| IDOR | UUID identifiers, no sequential IDs |
| Info Disclosure | Generic error messages |
| Broken Auth | No authentication (MVP) |

---

## Data Retention & Deletion

### Retention Schedule
| Data Type | Retention | Deletion Method |
|-----------|-----------|-----------------|
| Calculation inputs (session) | Session end | Memory cleanup |
| Financial plans | 30 days | Automated cron job |
| Generated reports | 7 days post-download | Automated cron job |
| API access logs | 30 days | Log rotation |
| Error logs | 90 days | Log rotation |
| Database backups | 30 days | Snapshot lifecycle |

### Deletion Process
1. **User-initiated**: Immediate soft delete, hard delete within 24 hours
2. **Automated**: Daily cron job at 02:00 UTC
3. **Verification**: Deletion confirmed in audit log
4. **Backups**: Expired per backup retention policy

### Right to be Forgotten
- Users can delete their financial plan at any time
- All associated data (plan, scenarios, reports) deleted
- Confirmation email not sent (no email collected)
- Process completes within 24 hours

---

## Third-Party Integrations

### Current Integrations
| Service | Purpose | Data Shared |
|---------|---------|-------------|
| PostgreSQL (Managed) | Primary database | Anonymous financial data |
| S3/R2 (Optional) | Report storage | Generated PDFs only |
| Vercel/Render | Hosting | No direct data access |

### Future Integrations (Planned)
| Service | Purpose | Data Protection |
|---------|---------|-----------------|
| FX Rate API | Real-time exchange rates | No user data sent |
| Email Service | Report delivery (opt-in) | Email + report only |
| Analytics | Usage metrics | Aggregated, no PII |

### Vendor Assessment
- All processors sign DPA (Data Processing Agreement)
- Security certifications verified (SOC 2, ISO 27001)
- Subprocessor list maintained
- Regular security reviews

---

## User Guidelines

### Safe Usage Practices
1. **Use HTTPS only** - Verify lock icon in browser
2. **Don't share financial plans** - Tokens are single-use
3. **Verify loan terms** - Contact lender directly before applying
4. **Don't enter sensitive data** - We never ask for passwords, OTPs, PINs
5. **Report suspicious activity** - Contact security@edufinance.ai

### What EduFinance AI Will Never Ask For
- Bank account numbers
- Credit/debit card details
- PAN/Aadhaar/passport numbers
- Passwords or OTPs
- Payment for calculations
- Loan application fees

### Phishing Awareness
- Official domain: `edufinance.ai` and `api.edufinance.ai`
- No subdomains for calculations
- No email attachments from us
- No urgent "verify your account" emails

---

## Contact Information

### Privacy Inquiries
- **Email**: privacy@edufinance.ai
- **Response Time**: Within 30 days (GDPR/DPDP)

### Security Reports
- **Email**: security@edufinance.ai
- **PGP Key**: Available on request
- **Response Time**: 48 hours acknowledgment

### General Support
- **Email**: support@edufinance.ai
- **GitHub Issues**: For bugs and feature requests

---

## Policy Updates

This document is reviewed quarterly and updated as needed. Material changes are communicated via:
- Website banner (if applicable)
- GitHub release notes
- Direct notification (if contact info provided)

**Last Updated**: December 2024
**Version**: 1.0
**Next Review**: March 2025