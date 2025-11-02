"""
Clinical Integration Guide for MONAI Hematological Cell Classification System
Provides step-by-step instructions for laboratory implementation
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

class ClinicalIntegrationGuide:
    """Clinical integration guide for hematology laboratories"""
    
    def __init__(self):
        self.guide_version = "1.0.0"
        self.created_date = datetime.now().strftime("%Y-%m-%d")
        
    def create_laboratory_setup_guide(self) -> Dict:
        """Create comprehensive laboratory setup guide"""
        
        setup_guide = {
            "title": "MONAI Hematology System - Laboratory Setup Guide",
            "version": self.guide_version,
            "created_date": self.created_date,
            "target_audience": "Laboratory Directors, IT Administrators, Hematology Staff",
            
            "prerequisites": {
                "hardware_requirements": {
                    "minimum": {
                        "cpu": "Intel i7-8700 or AMD Ryzen 7 2700",
                        "memory": "16GB RAM",
                        "storage": "500GB SSD",
                        "gpu": "NVIDIA GTX 1660 or equivalent",
                        "network": "1Gbps Ethernet"
                    },
                    "recommended": {
                        "cpu": "Intel i9-12900K or AMD Ryzen 9 5900X",
                        "memory": "32GB RAM",
                        "storage": "1TB NVMe SSD",
                        "gpu": "NVIDIA RTX 3080 or better",
                        "network": "10Gbps Ethernet"
                    }
                },
                
                "software_requirements": {
                    "operating_system": "Ubuntu 20.04 LTS or Windows 10/11",
                    "python": "3.8+",
                    "cuda": "11.8+",
                    "database": "PostgreSQL 13+ or MySQL 8+",
                    "web_server": "Apache 2.4+ or Nginx 1.20+"
                },
                
                "network_requirements": {
                    "bandwidth": "Minimum 100Mbps for image transfer",
                    "latency": "<50ms to hospital information systems",
                    "firewall": "Ports 80, 443, 5432 open",
                    "security": "TLS 1.3 encryption required"
                }
            },
            
            "installation_steps": {
                "step_1_hardware_setup": {
                    "title": "Hardware Installation",
                    "duration": "2-4 hours",
                    "description": "Install and configure hardware components",
                    "tasks": [
                        "Install GPU in laboratory workstation",
                        "Configure RAID storage for image data",
                        "Set up UPS backup power",
                        "Install network connections",
                        "Verify hardware compatibility"
                    ],
                    "verification": [
                        "Run hardware diagnostics",
                        "Test GPU CUDA compatibility",
                        "Validate network connectivity",
                        "Confirm storage performance"
                    ]
                },
                
                "step_2_software_installation": {
                    "title": "Software Installation",
                    "duration": "4-6 hours",
                    "description": "Install and configure required software",
                    "tasks": [
                        "Install operating system with security patches",
                        "Install Python 3.8+ and CUDA toolkit",
                        "Install MONAI framework and dependencies",
                        "Configure database server",
                        "Set up web server environment",
                        "Install monitoring and logging tools"
                    ],
                    "verification": [
                        "Test Python and CUDA installation",
                        "Verify MONAI framework import",
                        "Test database connectivity",
                        "Validate web server functionality"
                    ]
                },
                
                "step_3_system_configuration": {
                    "title": "System Configuration",
                    "duration": "2-3 hours",
                    "description": "Configure system settings and security",
                    "tasks": [
                        "Configure system security policies",
                        "Set up user access controls",
                        "Configure backup and recovery procedures",
                        "Set up monitoring and alerting",
                        "Configure audit logging",
                        "Establish data retention policies"
                    ],
                    "verification": [
                        "Test user authentication",
                        "Verify backup procedures",
                        "Test monitoring alerts",
                        "Validate audit logging"
                    ]
                },
                
                "step_4_integration_setup": {
                    "title": "Laboratory Integration",
                    "duration": "3-4 hours",
                    "description": "Integrate with existing laboratory systems",
                    "tasks": [
                        "Connect to laboratory information system (LIS)",
                        "Configure DICOM image handling",
                        "Set up HL7 messaging (if applicable)",
                        "Configure report generation",
                        "Test integration endpoints",
                        "Validate data flow"
                    ],
                    "verification": [
                        "Test LIS connectivity",
                        "Verify DICOM image processing",
                        "Test HL7 message handling",
                        "Validate report generation"
                    ]
                }
            }
        }
        
        return setup_guide
    
    def create_validation_protocol(self) -> Dict:
        """Create clinical validation protocol"""
        
        validation_protocol = {
            "title": "Clinical Validation Protocol",
            "version": self.guide_version,
            "purpose": "Establish clinical validity and reliability of AI system",
            
            "validation_stages": {
                "stage_1_technical_validation": {
                    "title": "Technical Validation",
                    "duration": "2-3 weeks",
                    "description": "Validate technical performance and reliability",
                    "components": {
                        "performance_testing": {
                            "metrics": [
                                "Processing time per slide",
                                "System uptime and availability",
                                "Memory and CPU utilization",
                                "Database query performance"
                            ],
                            "thresholds": {
                                "processing_time": "<30 seconds per slide",
                                "uptime": ">99.5%",
                                "memory_usage": "<16GB peak"
                            }
                        },
                        
                        "accuracy_testing": {
                            "metrics": [
                                "Overall classification accuracy",
                                "Per-class precision and recall",
                                "Confusion matrix analysis",
                                "ROC curve analysis"
                            ],
                            "thresholds": {
                                "accuracy": ">85%",
                                "apl_sensitivity": ">95%",
                                "blast_sensitivity": ">90%"
                            }
                        }
                    }
                },
                
                "stage_2_clinical_validation": {
                    "title": "Clinical Validation",
                    "duration": "4-6 weeks",
                    "description": "Validate clinical utility with expert hematologists",
                    "components": {
                        "retrospective_study": {
                            "sample_size": "500+ cases",
                            "case_selection": [
                                "Normal cases (50%)",
                                "Acute leukemia cases (30%)",
                                "Borderline cases (20%)"
                            ],
                            "expert_review": "3 board-certified hematologists",
                            "analysis_methods": [
                                "Inter-observer agreement",
                                "Time to diagnosis comparison",
                                "Clinical outcome correlation"
                            ]
                        },
                        
                        "prospective_study": {
                            "duration": "3 months",
                            "workflow": "AI results reviewed by hematologists",
                            "measures": [
                                "Diagnostic accuracy",
                                "Time savings",
                                "Clinical decision confidence",
                                "Cost-effectiveness"
                            ]
                        }
                    }
                },
                
                "stage_3_operational_validation": {
                    "title": "Operational Validation",
                    "duration": "2-4 weeks",
                    "description": "Validate integration with laboratory workflow",
                    "components": {
                        "workflow_integration": {
                            "test_scenarios": [
                                "Routine case processing",
                                "Emergency case handling",
                                "Batch processing",
                                "Quality control procedures"
                            ],
                            "metrics": [
                                "Throughput efficiency",
                                "Error rate",
                                "User satisfaction",
                                "Training requirements"
                            ]
                        }
                    }
                }
            },
            
            "documentation_requirements": {
                "validation_plan": "Detailed validation protocol document",
                "test_procedures": "Step-by-step testing procedures",
                "data_collection_forms": "Standardized data collection tools",
                "analysis_reports": "Statistical analysis and results",
                "clinical_correlation": "Expert hematologist validation reports",
                "risk_assessment": "Clinical risk analysis document"
            }
        }
        
        return validation_protocol
    
    def create_training_program(self) -> Dict:
        """Create comprehensive training program"""
        
        training_program = {
            "title": "Laboratory Staff Training Program",
            "version": self.guide_version,
            "target_audience": "Laboratory technicians, hematologists, pathologists",
            
            "training_modules": {
                "module_1_system_overview": {
                    "title": "AI System Overview",
                    "duration": "2 hours",
                    "format": "Lecture + Demonstration",
                    "objectives": [
                        "Understand AI capabilities and limitations",
                        "Learn 5-step classification workflow",
                        "Recognize system outputs and confidence scores"
                    ],
                    "content": [
                        "Introduction to AI in hematology",
                        "System architecture overview",
                        "Classification pipeline explanation",
                        "Demo of system interface"
                    ],
                    "assessment": "Quiz (80% passing score)"
                },
                
                "module_2_clinical_interpretation": {
                    "title": "Clinical Interpretation",
                    "duration": "4 hours",
                    "format": "Case-based learning",
                    "objectives": [
                        "Interpret AI results in clinical context",
                        "Recognize false positives and negatives",
                        "Apply clinical decision protocols"
                    ],
                    "content": [
                        "Normal vs abnormal cell recognition",
                        "Blast cell identification features",
                        "APL emergency detection criteria",
                        "Clinical correlation exercises"
                    ],
                    "assessment": "Case study review (3 cases minimum)"
                },
                
                "module_3_emergency_protocols": {
                    "title": "Emergency Protocols",
                    "duration": "2 hours",
                    "format": "Simulation + Role-play",
                    "objectives": [
                        "Execute APL detection protocols",
                        "Manage high blast count alerts",
                        "Coordinate emergency consultations"
                    ],
                    "content": [
                        "APL emergency workflow",
                        "Communication protocols",
                        "Escalation procedures",
                        "Documentation requirements"
                    ],
                    "assessment": "Simulation exercise (pass/fail)"
                },
                
                "module_4_quality_assurance": {
                    "title": "Quality Assurance",
                    "duration": "2 hours",
                    "format": "Hands-on practice",
                    "objectives": [
                        "Perform quality control checks",
                        "Validate AI results",
                        "Troubleshoot common issues"
                    ],
                    "content": [
                        "Quality control procedures",
                        "Result validation protocols",
                        "Error identification and correction",
                        "Documentation requirements"
                    ],
                    "assessment": "Practical examination"
                },
                
                "module_5_system_administration": {
                    "title": "System Administration",
                    "duration": "3 hours",
                    "format": "Hands-on training",
                    "objectives": [
                        "Perform basic system maintenance",
                        "Manage user accounts",
                        "Configure system parameters"
                    ],
                    "content": [
                        "User account management",
                        "System configuration",
                        "Backup and recovery",
                        "Troubleshooting procedures"
                    ],
                    "assessment": "System operation test"
                }
            },
            
            "certification_requirements": {
                "initial_certification": {
                    "required_modules": ["Module 1", "Module 2", "Module 3"],
                    "assessment_methods": [
                        "Written examination",
                        "Practical skills test",
                        "Case interpretation evaluation"
                    ],
                    "passing_criteria": "80% overall score",
                    "certification_period": "Valid for 2 years"
                },
                
                "ongoing_competency": {
                    "annual_training": "8 hours continuing education",
                    "competency_assessment": "Annual case review",
                    "refresher_training": "Required every 2 years"
                }
            }
        }
        
        return training_program
    
    def create_emergency_protocols(self) -> Dict:
        """Create emergency response protocols"""
        
        emergency_protocols = {
            "title": "Emergency Response Protocols",
            "version": self.guide_version,
            "purpose": "Ensure rapid response to critical findings",
            
            "alert_levels": {
                "level_1_routine": {
                    "title": "Routine",
                    "criteria": "Normal findings or low-risk abnormalities",
                    "response_time": "Within 2 hours",
                    "actions": [
                        "Standard reporting procedures",
                        "Routine hematologist review",
                        "Normal workflow continuation"
                    ]
                },
                
                "level_2_high_priority": {
                    "title": "High Priority",
                    "criteria": "Increased blasts (5-20%) or suspicious morphology",
                    "response_time": "Within 30 minutes",
                    "actions": [
                        "Immediate hematologist notification",
                        "Expedited flow cytometry order",
                        "Priority case processing",
                        "Patient contact for urgent follow-up"
                    ]
                },
                
                "level_3_urgent": {
                    "title": "Urgent",
                    "criteria": "High blast count (>20%) or suspected acute leukemia",
                    "response_time": "Within 15 minutes",
                    "actions": [
                        "Immediate hematologist contact",
                        "Page on-call hematologist",
                        "Emergency consultation initiation",
                        "Family notification (if authorized)",
                        "Prepare for admission coordination"
                    ]
                },
                
                "level_4_emergency": {
                    "title": "Emergency - APL Suspected",
                    "criteria": "APL detection with high confidence",
                    "response_time": "IMMEDIATE (within 5 minutes)",
                    "actions": [
                        "EMERGENCY: Call hematologist IMMEDIATELY",
                        "Page attending hematologist",
                        "Contact oncology emergency line",
                        "Notify nursing supervisor",
                        "Prepare ATRA medication availability",
                        "Monitor for DIC development",
                        "Document all communications"
                    ]
                }
            },
            
            "communication_protocols": {
                "internal_communication": {
                    "hematologist_notification": {
                        "method": "Direct phone call + pager",
                        "information_to_provide": [
                            "Patient demographics",
                            "APL detection confidence",
                            "Morphological findings",
                            "Clinical history summary"
                        ],
                        "documentation": "Time, method, and recipient of notification"
                    },
                    
                    "nursing_notification": {
                        "method": "Phone call to primary nurse",
                        "information_to_provide": [
                            "Emergency status",
                            "Patient location",
                            "Required monitoring",
                            "Contact information"
                        ]
                    }
                },
                
                "external_communication": {
                    "referring_physician": {
                        "method": "Direct physician contact",
                        "timing": "Within 15 minutes of APL detection",
                        "information_to_provide": [
                            "Urgent nature of findings",
                            "Recommended immediate actions",
                            "Contact information for questions"
                        ]
                    },
                    
                    "patient_family": {
                        "method": "Physician-mediated communication only",
                        "protocol": "Hematologist or attending physician must communicate results",
                        "documentation": "Time and content of family notification"
                    }
                }
            },
            
            "escalation_procedures": {
                "failed_contact_attempts": {
                    "step_1": "Call hematologist office (business hours)",
                    "step_2": "Page hematologist through paging system",
                    "step_3": "Call hematology emergency line",
                    "step_4": "Contact on-call internal medicine physician",
                    "step_5": "Notify nursing supervisor and department director",
                    "step_6": "Document all attempts and outcomes"
                }
            },
            
            "documentation_requirements": {
                "critical_findings": [
                    "Exact time of AI detection",
                    "Confidence scores and thresholds",
                    "Morphological features identified",
                    "All communication attempts",
                    "Healthcare provider responses",
                    "Actions taken and timing",
                    "Patient monitoring details"
                ]
            }
        }
        
        return emergency_protocols
    
    def create_maintenance_guide(self) -> Dict:
        """Create system maintenance and support guide"""
        
        maintenance_guide = {
            "title": "System Maintenance and Support Guide",
            "version": self.guide_version,
            "purpose": "Ensure reliable system operation and optimal performance",
            
            "preventive_maintenance": {
                "daily_tasks": [
                    "Check system status dashboard",
                    "Review error logs",
                    "Verify database connectivity",
                    "Monitor disk space usage",
                    "Check backup completion"
                ],
                
                "weekly_tasks": [
                    "Review system performance metrics",
                    "Update security patches",
                    "Clean temporary files",
                    "Validate backup restoration",
                    "Review user access logs"
                ],
                
                "monthly_tasks": [
                    "Complete system health assessment",
                    "Review and update documentation",
                    "Performance optimization review",
                    "Security audit",
                    "Disaster recovery testing"
                ],
                
                "quarterly_tasks": [
                    "Model performance evaluation",
                    "Clinical correlation review",
                    "User satisfaction survey",
                    "System upgrade assessment",
                    "Regulatory compliance review"
                ]
            },
            
            "troubleshooting_guide": {
                "common_issues": {
                    "slow_processing": {
                        "symptoms": ["Extended processing times", "System lag"],
                        "causes": [
                            "Insufficient RAM",
                            "GPU memory issues",
                            "Database performance",
                            "Network latency"
                        ],
                        "solutions": [
                            "Check GPU memory usage",
                            "Restart database services",
                            "Optimize database queries",
                            "Check network connectivity"
                        ]
                    },
                    
                    "classification_errors": {
                        "symptoms": ["Unusual classification results", "Low confidence scores"],
                        "causes": [
                            "Poor image quality",
                            "Model drift",
                            "Preprocessing errors",
                            "Staining variations"
                        ],
                        "solutions": [
                            "Verify image quality",
                            "Check preprocessing pipeline",
                            "Review model performance metrics",
                            "Consider model retraining"
                        ]
                    },
                    
                    "system_unavailability": {
                        "symptoms": ["Service unavailable", "Connection errors"],
                        "causes": [
                            "Hardware failure",
                            "Software crash",
                            "Network issues",
                            "Database problems"
                        ],
                        "solutions": [
                            "Restart services",
                            "Check hardware status",
                            "Verify network connectivity",
                            "Restore from backup if necessary"
                        ]
                    }
                }
            },
            
            "support_procedures": {
                "tier_1_support": {
                    "scope": "Basic troubleshooting and user assistance",
                    "personnel": "Laboratory technicians",
                    "responsibilities": [
                        "User account support",
                        "Basic troubleshooting",
                        "Escalation procedures",
                        "Documentation maintenance"
                    ]
                },
                
                "tier_2_support": {
                    "scope": "Technical troubleshooting and system configuration",
                    "personnel": "IT administrators",
                    "responsibilities": [
                        "System configuration",
                        "Performance optimization",
                        "Security management",
                        "Database administration"
                    ]
                },
                
                "tier_3_support": {
                    "scope": "Advanced technical and clinical support",
                    "personnel": "System developers and medical advisors",
                    "responsibilities": [
                        "Model development and updates",
                        "Clinical validation",
                        "Custom feature development",
                        "Regulatory compliance"
                    ]
                }
            },
            
            "backup_and_recovery": {
                "backup_strategy": {
                    "daily_backups": "Full system backup",
                    "incremental_backups": "Every 4 hours during operation",
                    "retention_period": "30 days",
                    "offsite_storage": "Encrypted cloud storage"
                },
                
                "recovery_procedures": {
                    "data_recovery": [
                        "Identify affected data",
                        "Select appropriate backup",
                        "Restore to isolated environment",
                        "Validate data integrity",
                        "Restore to production system"
                    ],
                    
                    "system_recovery": [
                        "Assess system damage",
                        "Prepare recovery environment",
                        "Restore from system backup",
                        "Reconfigure system settings",
                        "Validate functionality"
                    ]
                }
            }
        }
        
        return maintenance_guide

def create_complete_integration_guide() -> Dict:
    """Create complete clinical integration guide"""
    
    guide = ClinicalIntegrationGuide()
    
    complete_guide = {
        "title": "MONAI Hematological Cell Classification System - Complete Clinical Integration Guide",
        "version": "1.0.0",
        "created_date": datetime.now().strftime("%Y-%m-%d"),
        "sections": {
            "laboratory_setup": guide.create_laboratory_setup_guide(),
            "validation_protocol": guide.create_validation_protocol(),
            "training_program": guide.create_training_program(),
            "emergency_protocols": guide.create_emergency_protocols(),
            "maintenance_guide": guide.create_maintenance_guide()
        }
    }
    
    return complete_guide

def save_integration_guide(guide: Dict, output_path: str):
    """Save integration guide to JSON file"""
    
    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(guide, f, indent=2)
    
    print(f"✅ Clinical integration guide saved to: {output_file}")

def main():
    """Generate complete clinical integration guide"""
    
    print("🏥 MONAI Hematology - Clinical Integration Guide Generator")
    print("=" * 70)
    
    # Generate complete guide
    guide = create_complete_integration_guide()
    
    # Save guide
    output_path = "/workspace/hematology_classifier/docs/clinical_integration_guide.json"
    save_integration_guide(guide, output_path)
    
    print("\n📋 Integration Guide Sections:")
    for section_name, section_data in guide["sections"].items():
        print(f"   • {section_data['title']}")
    
    print(f"\n💾 Guide saved to: {output_path}")
    print("\n✅ Clinical integration guide generation completed!")

if __name__ == "__main__":
    main()