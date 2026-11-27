# Service Level Agreement (SLA)
**Client:** Jamaican Aluminium Window/Fabrication Business
**Service:** Window Measurement Computer Vision System
**Effective Date:** [Upon Go-Live]
**Review Period:** Quarterly

---

## 1. Service Overview

**Description:** AI-powered measurement system that allows customers to photograph window/door openings with a reference marker and receive accurate real-world dimensions with confidence scores and annotated images.

**Service Hours:**
- **System Availability:** 24/7
- **Standard Support:** Monday–Friday, 9:00 AM – 5:00 PM EST
- **After-Hours Support:** Available for critical incidents (P1)

**Contact Methods:**
- Primary: [support email or WhatsApp]
- Emergency: [WhatsApp for P1 incidents]

---

## 2. Uptime & Availability Commitments

### 2.1 Uptime Guarantee

| Service Component | Uptime Target | Measurement Period |
|-------------------|---------------|-------------------|
| Web Application | **99.0%** | Monthly |
| Supabase Database | **99.5%** | Monthly |
| Computer Vision API | **99.0%** | Monthly |

**Monthly Uptime Calculation:**
```
Uptime % = (Total Minutes - Downtime Minutes) / Total Minutes × 100
```

**Exclusions from Uptime:**
- Scheduled maintenance (with 48-hour advance notice)
- Supabase infrastructure failures
- Internet connectivity issues (client or end-user side)

### 2.2 Scheduled Maintenance

- **Frequency:** Monthly (as needed)
- **Window:** Sunday, 2:00 AM – 6:00 AM EST
- **Notice:** Minimum 48 hours via WhatsApp/email
- **Maximum Duration:** 4 hours per maintenance window

---

## 3. Support Response & Resolution Times

### 3.1 Incident Priority Levels

| Priority | Definition | Example |
|----------|------------|---------|
| **P1 - Critical** | System completely unavailable | Website down, database unavailable |
| **P2 - High** | Measurements failing or inaccurate | Vision processing errors, wrong dimensions |
| **P3 - Medium** | Minor feature issue with workaround | Slow image upload, UI glitch |
| **P4 - Low** | Cosmetic issue or enhancement | Typo, feature request |

### 3.2 Response & Resolution Targets

| Priority | Initial Response | Resolution Target |
|----------|-----------------|-------------------|
| **P1** | **1 hour** | **4 hours** |
| **P2** | **4 hours** | **24 hours** |
| **P3** | **24 hours** | **5 business days** |
| **P4** | **5 business days** | Best effort |

---

## 4. Performance Metrics

### 4.1 Service-Specific Metrics

| Metric | Target | Notes |
|--------|--------|-------|
| **Measurement Accuracy** | ±6–19mm (inside tolerance) | Per test validation |
| **Processing Time** | < 10 seconds per image | ArUco detection + dimension calculation |
| **Image Upload** | < 30 seconds | For images up to 10MB |
| **Confidence Score** | > 80% for valid images | Measurement reliability indicator |

### 4.2 Monthly Reporting

Client receives monthly report including:
- Uptime percentage
- Total measurements processed
- Average accuracy (where validation data available)
- Incident summary
- Usage trends

**Delivery:** First business day of following month

---

## 5. Data & Security Commitments

### 5.1 Data Protection

- **Encryption:** TLS 1.3 in transit, Supabase encryption at rest
- **Backup Frequency:** Daily automated (Supabase managed)
- **Backup Retention:** 30 days
- **Data Location:** Supabase US region
- **Image Storage:** Secure, customer images deleted after 90 days (configurable)

### 5.2 Security Standards

- **HTTPS-Only:** All communications encrypted
- **CORS Protection:** Configured for production domain only
- **Input Validation:** Image size limits, format validation
- **Test Coverage:** 18 passing integration tests

### 5.3 Data Recovery

- **Recovery Point Objective (RPO):** 24 hours
- **Recovery Time Objective (RTO):** 4 hours

---

## 6. Client Responsibilities

To maintain service levels, client agrees to:

1. **Provide Clear Photos:** Ensure customers follow measurement guide
2. **Report Issues:** Notify support promptly of measurement errors
3. **Validation Data:** Provide physical measurements when available for accuracy verification
4. **Maintain CORS Whitelist:** Notify us of domain changes

---

## 7. Service Credits (Uptime Remediation)

If monthly uptime falls below 99.0%:

| Monthly Uptime Achieved | Service Credit |
|------------------------|----------------|
| < 99.0% but ≥ 98.0% | 10% monthly fee |
| < 98.0% but ≥ 95.0% | 25% monthly fee |
| < 95.0% | 50% monthly fee |

**Credit Request Process:**
1. Submit request within 30 days of incident month
2. Credits applied to next month's invoice
3. Credits are sole remedy for SLA breaches

---

## 8. Known Limitations

- **Physical Marker Requirement:** Measurements require printed ArUco marker in frame
- **Lighting Conditions:** Poor lighting may affect accuracy
- **Camera Quality:** Smartphone camera quality impacts measurement precision
- **Marker Detection:** Damaged or partially obscured markers may fail detection

---

## 9. SLA Review & Amendments

- **Review Frequency:** Quarterly
- **Amendment Process:** Mutual written agreement
- **Notice Period:** 30 days for SLA changes

---

**Document Version:** 1.0
**Created:** 2026-08-15
**Next Review:** 2026-11-15
