from collections import OrderedDict

CAF_PILLARS = OrderedDict({
    "Infrastructure Modernization": [
        "Landing Zone Design & Deployment",
        "Network Architecture (Hub-Spoke / VWAN)",
        "Identity & Access Management (Entra ID)",
        "Subscription & Management Group Strategy",
        "Azure Policy & Governance Guardrails",
        "Cost Management & FinOps",
        "Monitoring & Observability (Azure Monitor)",
        "IaC / Bicep / Terraform Pipelines",
    ],
    "Application Modernization": [
        "App Assessment & Rationalization",
        "Containerization (AKS / ACA)",
        "API Management & Integration",
        "CI/CD Pipeline Design (Azure DevOps / GitHub)",
        "Serverless Workloads (Functions / Logic Apps)",
        "App Service Migration",
    ],
    "Data & AI": [
        "Data Platform Design (SQL MI / Cosmos DB / Synapse)",
        "Data Migration (DMS / ADF)",
        "Azure OpenAI Integration",
        "Power BI / Analytics",
        "Data Governance (Purview)",
    ],
    "Security & Compliance": [
        "Microsoft Defender for Cloud",
        "Sentinel (SIEM/SOAR)",
        "Key Vault & Secrets Management",
        "Zero Trust Architecture",
        "Compliance & Regulatory Mapping",
    ],
    "Resiliency & Operations": [
        "BCDR Strategy (ASR / Backup)",
        "High Availability Design",
        "Chaos Engineering & Testing",
        "Operational Excellence Playbooks",
    ],
})

DELIVERY_MODEL = OrderedDict({
    "Microsoft CAF Team": [
        "Architecture Design",
        "Best Practices & Frameworks",
        "Skilling & Enablement",
        "Governance Templates",
    ],
    "Partner / SI": [
        "Implementation & Deployment",
        "Managed Services",
        "Custom Development",
    ],
    "Customer": [
        "Business Requirements",
        "UAT & Validation",
        "Change Management",
    ],
})
