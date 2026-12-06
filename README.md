# CloudOps Sentinel — Intelligent Incident Detection & Monitoring

A Python-based Cloud Operations monitoring tool that detects system resource issues, collects AWS CloudWatch metrics, records incidents, manages incident lifecycles, and sends email notifications for critical events.

CloudOps Sentinel demonstrates practical Cloud Support and Cloud Operations concepts through local system monitoring, AWS integration, incident detection, notification workflows, and automated testing.

## Key Features

- **Local System Monitoring:** Monitor CPU, memory, and disk utilization using `psutil`.
- **AWS CloudWatch Integration:** Retrieve EC2 CPU utilization metrics using Boto3.
- **Incident Detection:** Classify resource issues as WARNING or CRITICAL.
- **Incident Reporting:** Generate unique incident IDs and store incident records in JSONL format.
- **Incident History:** Review previously detected incidents.
- **Incident Filtering:** Filter incidents by severity and monitoring source.
- **SNS Email Notifications:** Publish critical incident notifications through Amazon SNS.
- **Incident Lifecycle Management:** Acknowledge and resolve incidents with timestamps, actor information, and investigation notes.
- **Recovery Recommendations:** Suggest investigation or manual review actions based on incident severity.
- **Automated Testing:** Validate monitoring, detection, reporting, lifecycle management, and notification workflows using pytest.

## Architecture

```mermaid
flowchart TD
    A[Local System] --> B[CPU / Memory / Disk Monitoring]
    C[AWS EC2] --> D[Amazon CloudWatch]
    D --> E[Boto3 Integration]

    B --> F[Incident Detection Engine]
    E --> F

    F --> G[Severity Classification]
    G --> H[Incident Reporting and JSONL History]
    G --> I[Recovery Recommendations]
    G --> J{Critical Incident?}

    J -->|Yes| K[Amazon SNS]
    K --> L[Email Notification]
    J -->|No| M[No Critical Alert]

    H --> N[Incident Acknowledgement]
    N --> O[Incident Resolution]
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| AWS EC2 | Cloud compute monitoring source |
| Amazon CloudWatch | EC2 CPU metrics |
| Amazon SNS | Incident email notifications |
| Boto3 | AWS service integration |
| psutil | Local system monitoring |
| Linux | Cloud and system administration concepts |
| pytest | Automated testing |
| python-dotenv | Environment variable management |
| Git and GitHub | Version control |

## Project Structure

```text
cloudops-sentinel/
│
├── src/
│   ├── detection/
│   │   └── incident_detector.py
│   │
│   ├── monitoring/
│   │   ├── system_monitor.py
│   │   └── cloudwatch.py
│   │
│   ├── notifications/
│   │   ├── __init__.py
│   │   └── sns_notifier.py
│   │
│   ├── recovery/
│   │   ├── __init__.py
│   │   └── recovery_engine.py
│   │
│   ├── reporting/
│   │   ├── incident_report.py
│   │   ├── incident_history.py
│   │   └── incident_lifecycle.py
│   │
│   └── main.py
│
├── tests/
│   ├── test_cloudwatch.py
│   ├── test_cloudwatch_integration.py
│   ├── test_incident_detector.py
│   ├── test_incident_history.py
│   ├── test_incident_lifecycle.py
│   ├── test_incident_report.py
│   ├── test_local_monitoring_integration.py
│   ├── test_recovery_engine.py
│   ├── test_sns_integration.py
│   ├── test_sns_notifier.py
│   └── test_system_monitor.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Incident Severity Rules

The current detection thresholds are:

| Resource utilization | Classification |
|---|---|
| Below 80% | Normal |
| 80% to below 95% | WARNING |
| 95% and above | CRITICAL |

These thresholds are defined in the incident detection implementation.

The same severity classification approach is applied to CPU, memory, and disk utilization.

## Incident Lifecycle

Every recorded incident receives a unique ID.

```text
DETECTED
   |
   v
ACKNOWLEDGED
   |
   v
RESOLVED
```

Lifecycle events record:

- Incident ID
- Event status
- Timestamp
- Actor information
- Optional investigation notes

The application validates lifecycle transitions and prevents invalid sequential transitions, such as resolving an incident before acknowledgement.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jobin2790/cloudops-sentinel.git
cd cloudops-sentinel
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
SNS_TOPIC_ARN=your_sns_topic_arn
```

Do not commit `.env` files, AWS credentials, or other secrets to GitHub.

### 5. Configure AWS credentials

Configure an appropriate AWS identity using the AWS CLI:

```bash
aws configure
```

Use IAM permissions following the principle of least privilege.

The AWS functionality requires appropriate CloudWatch read access and SNS publishing permissions. Local monitoring can be used independently of AWS credentials.

### 6. Run the application

```bash
python -m src.main
```

Follow the interactive menu to monitor local resources, retrieve AWS metrics, review incidents, and manage incident lifecycles.

## Running Tests

Run the complete automated test suite:

```bash
python -m pytest -v
```

**Latest verified result: 74 tests passed.**

The test suite includes unit and integration-style tests, with AWS service interactions mocked where appropriate.

Passing automated tests does not establish that every live AWS workflow has been verified.

## AWS Integration Notes

- EC2 CPU utilization is retrieved from Amazon CloudWatch through Boto3.
- SNS email notification publishing was tested successfully.
- The application includes critical-incident SNS notification integration.
- Native CloudWatch alarm email delivery has not been fully verified.
- Live EC2 metric monitoring has not been demonstrated against an active EC2 instance in the current verified project state.
- AWS resources, IAM permissions, and SNS subscriptions must be configured separately.
- AWS usage may incur charges. Review current pricing and account eligibility before creating resources.

## Safety and Recovery

CloudOps Sentinel provides recovery recommendations; it does not automatically restart EC2 instances or modify production infrastructure.

- WARNING incidents receive an investigation recommendation.
- CRITICAL incidents require manual review.
- Notifications are sent for critical incidents when SNS is configured.

This design keeps recovery decisions under human control rather than performing potentially unsafe infrastructure changes automatically.

## Skills Demonstrated

- Python application development
- Linux and system resource monitoring
- AWS CloudWatch integration
- AWS SNS notification workflows
- Boto3 and AWS SDK usage
- Incident detection and severity classification
- Incident reporting and history management
- Incident acknowledgement and resolution
- JSONL data handling
- Unit and integration-style testing
- Git and GitHub version control

## Demo Screenshots

### 1. Local System Monitoring
![Local Monitoring](screenshots/01-local-monitoring.webp)

### 2. Incident History
![Incident History](screenshots/02-incident-history.webp)

### 3. Incident Acknowledgement
![Incident Acknowledgement](screenshots/03-incident-acknowledgement-process.webp)

### 4. Incident Lifecycle
![Incident Lifecycle](screenshots/04-incident-lifecycle.webp)

### 5. Resolved Incident History
![Resolved Incident History](screenshots/05-resolved-incident-history.webp)

## Author

**Jobin George**

- GitHub: https://github.com/jobin2790
- Portfolio: https://jobin-george.netlify.app

---