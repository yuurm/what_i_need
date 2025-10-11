import json
from datetime import datetime

# Создаем полный n8n workflow JSON для AI агента анализа микросервисов
n8n_workflow = {
    "name": "AI Agent для анализа микросервисов Spring Boot",
    "nodes": [
        # 1. Trigger Node - GitLab Webhook
        {
            "parameters": {
                "httpMethod": "POST",
                "path": "gitlab-webhook",
                "options": {}
            },
            "id": "gitlab_webhook_trigger",
            "name": "GitLab Webhook",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 1,
            "position": [240, 300],
            "webhookId": "gitlab-microservices-analysis"
        },
        
        # 2. Trigger Node - Jira Webhook  
        {
            "parameters": {
                "httpMethod": "POST",
                "path": "jira-webhook",
                "options": {}
            },
            "id": "jira_webhook_trigger", 
            "name": "Jira Webhook",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 1,
            "position": [240, 500],
            "webhookId": "jira-task-analysis"
        },

        # 3. Event Router - определяет тип события
        {
            "parameters": {
                "conditions": {
                    "options": {
                        "caseSensitive": True,
                        "leftValue": "",
                        "typeValidation": "strict"
                    },
                    "conditions": [
                        {
                            "leftValue": "={{ $json.object_kind }}",
                            "rightValue": "merge_request",
                            "operator": {
                                "type": "string",
                                "operation": "equals"
                            }
                        }
                    ],
                    "combinator": "and"
                }
            },
            "id": "event_router",
            "name": "Event Router",
            "type": "n8n-nodes-base.if",
            "typeVersion": 1,
            "position": [440, 400]
        },

        # 4. GitLab Data Collector
        {
            "parameters": {
                "url": "={{ $json.project.http_url_to_repo }}/api/v4/projects/{{ $json.project.id }}/repository/files",
                "authentication": "predefinedCredentialType",
                "nodeCredentialType": "gitlabApi",
                "options": {},
                "queryParameters": {
                    "parameters": [
                        {
                            "name": "ref",
                            "value": "={{ $json.object_attributes.source_branch }}"
                        },
                        {
                            "name": "recursive",
                            "value": "true"
                        }
                    ]
                }
            },
            "id": "gitlab_data_collector",
            "name": "GitLab Data Collector",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.1,
            "position": [640, 300]
        },

        # 5. Confluence Context Getter
        {
            "parameters": {
                "url": "https://your-domain.atlassian.net/wiki/rest/api/content",
                "authentication": "predefinedCredentialType", 
                "nodeCredentialType": "confluenceApi",
                "options": {},
                "queryParameters": {
                    "parameters": [
                        {
                            "name": "spaceKey",
                            "value": "{{ $json.project.namespace.name }}"
                        },
                        {
                            "name": "title",
                            "value": "={{ $json.object_attributes.title }}"
                        },
                        {
                            "name": "expand",
                            "value": "body.storage,version"
                        }
                    ]
                }
            },
            "id": "confluence_context",
            "name": "Confluence Context",
            "type": "n8n-nodes-base.httpRequest", 
            "typeVersion": 4.1,
            "position": [640, 450]
        },

        # 6. Jira Issue Details
        {
            "parameters": {
                "url": "https://your-domain.atlassian.net/rest/api/3/search",
                "authentication": "predefinedCredentialType",
                "nodeCredentialType": "jiraApi",
                "options": {},
                "queryParameters": {
                    "parameters": [
                        {
                            "name": "jql",
                            "value": "project = {{ $json.project.namespace.name }} AND summary ~ \"{{ $json.object_attributes.title }}\""
                        },
                        {
                            "name": "expand",
                            "value": "changelog,attachments,comments"
                        }
                    ]
                }
            },
            "id": "jira_issue_details",
            "name": "Jira Issue Details", 
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.1,
            "position": [640, 600]
        },

        # 7. Code Analysis Node
        {
            "parameters": {
                "jsCode": `
// Анализ Java/Spring Boot кода
const codeFiles = $input.all();
const analysisResults = {
    securityIssues: [],
    codeQualityIssues: [],
    architectureIssues: [],
    springBootIssues: []
};

for (const file of codeFiles) {
    const content = file.json.content;
    const fileName = file.json.file_path;
    
    // Security analysis
    if (content.includes('@RequestParam') && !content.includes('@Valid')) {
        analysisResults.securityIssues.push({
            file: fileName,
            issue: 'Missing input validation on @RequestParam',
            severity: 'HIGH',
            line: content.split('@RequestParam')[0].split('\n').length
        });
    }
    
    if (content.includes('management.endpoints.web.exposure.include=*')) {
        analysisResults.securityIssues.push({
            file: fileName,
            issue: 'All Actuator endpoints exposed',
            severity: 'CRITICAL',
            recommendation: 'Expose only necessary endpoints'
        });
    }
    
    // Code quality analysis
    if (content.includes('@Autowired') && content.includes('private')) {
        analysisResults.codeQualityIssues.push({
            file: fileName,
            issue: 'Field injection detected, prefer constructor injection',
            severity: 'MEDIUM'
        });
    }
    
    // Architecture analysis
    if (fileName.includes('Controller') && content.includes('new ')) {
        analysisResults.architectureIssues.push({
            file: fileName,
            issue: 'Direct instantiation in Controller, use dependency injection',
            severity: 'HIGH'
        });
    }
    
    // Spring Boot specific
    if (content.includes('@SpringBootApplication') && content.includes('scanBasePackages')) {
        analysisResults.springBootIssues.push({
            file: fileName,
            issue: 'Explicit package scanning detected, consider default scanning',
            severity: 'LOW'
        });
    }
}

return [{ json: analysisResults }];
`
            },
            "id": "code_analysis", 
            "name": "Code Analysis",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [840, 300]
        },

        # 8. Security Scanner Integration
        {
            "parameters": {
                "url": "https://api.snyk.io/v1/test",
                "authentication": "predefinedCredentialType",
                "nodeCredentialType": "snykApi",
                "method": "POST",
                "sendBody": True,
                "bodyParameters": {
                    "parameters": [
                        {
                            "name": "packageManager",
                            "value": "maven"
                        },
                        {
                            "name": "targetFile", 
                            "value": "pom.xml"
                        }
                    ]
                }
            },
            "id": "security_scanner",
            "name": "Security Scanner (Snyk)",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.1,
            "position": [840, 150]
        },

        # 9. SonarQube Quality Gate
        {
            "parameters": {
                "url": "https://sonarqube.your-domain.com/api/qualitygates/project_status",
                "authentication": "predefinedCredentialType",
                "nodeCredentialType": "sonarQubeApi",
                "queryParameters": {
                    "parameters": [
                        {
                            "name": "projectKey",
                            "value": "={{ $json.project.path_with_namespace }}"
                        }
                    ]
                }
            },
            "id": "sonarqube_quality_gate",
            "name": "SonarQube Quality Gate",
            "type": "n8n-nodes-base.httpRequest", 
            "typeVersion": 4.1,
            "position": [840, 450]
        },

        # 10. AI Agent Core - OpenAI Analysis
        {
            "parameters": {
                "model": "gpt-4",
                "messages": {
                    "values": [
                        {
                            "role": "system",
                            "content": `Ты эксперт по разработке микросервисов на Spring Boot. 
Проанализируй предоставленные данные и дай конкретные рекомендации по:
1. Исправлению найденных уязвимостей безопасности
2. Улучшению качества кода  
3. Оптимизации архитектуры микросервисов
4. Повышению наблюдаемости и отказоустойчивости
5. Соответствию best practices Spring Boot

Предоставь конкретные примеры кода для исправлений.`
                        },
                        {
                            "role": "user", 
                            "content": `Анализ кода: {{ $json }}
Проблемы безопасности: {{ $('security_scanner').item.json }}
Качество кода: {{ $('sonarqube_quality_gate').item.json }}
Контекст задачи: {{ $('jira_issue_details').item.json.issues[0].fields.summary }}
Документация: {{ $('confluence_context').item.json.results[0].body.storage.value }}`
                        }
                    ]
                },
                "options": {
                    "temperature": 0.3,
                    "maxTokens": 2000
                }
            },
            "id": "ai_agent_core",
            "name": "AI Agent Core (OpenAI)",
            "type": "n8n-nodes-base.openAi",
            "typeVersion": 1,
            "position": [1040, 350]
        },

        # 11. Recommendation Generator
        {
            "parameters": {
                "jsCode": `
const aiResponse = $input.first().json.choices[0].message.content;
const codeAnalysis = $('code_analysis').first().json;
const securityIssues = $('security_scanner').first().json;

const recommendations = {
    summary: {
        totalIssues: codeAnalysis.securityIssues.length + codeAnalysis.codeQualityIssues.length + codeAnalysis.architectureIssues.length,
        criticalIssues: codeAnalysis.securityIssues.filter(issue => issue.severity === 'CRITICAL').length,
        aiRecommendations: aiResponse
    },
    actionItems: [
        ...codeAnalysis.securityIssues.map(issue => ({
            category: 'Security',
            priority: issue.severity,
            description: issue.issue,
            file: issue.file,
            recommendation: issue.recommendation || 'See AI analysis for details'
        })),
        ...codeAnalysis.codeQualityIssues.map(issue => ({
            category: 'Code Quality',
            priority: issue.severity, 
            description: issue.issue,
            file: issue.file
        })),
        ...codeAnalysis.architectureIssues.map(issue => ({
            category: 'Architecture',
            priority: issue.severity,
            description: issue.issue, 
            file: issue.file
        }))
    ],
    codeExamples: extractCodeExamples(aiResponse),
    nextSteps: [
        'Review security vulnerabilities immediately',
        'Implement suggested architecture improvements', 
        'Update unit tests for modified code',
        'Schedule code review with senior developer'
    ]
};

function extractCodeExamples(text) {
    const codeBlocks = text.match(/\`\`\`[\s\S]*?\`\`\`/g) || [];
    return codeBlocks.map(block => block.replace(/\`\`\`/g, ''));
}

return [{ json: recommendations }];
`
            },
            "id": "recommendation_generator",
            "name": "Recommendation Generator", 
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [1240, 350]
        },

        # 12. Report Generator
        {
            "parameters": {
                "jsCode": `
const recommendations = $input.first().json;
const timestamp = new Date().toISOString();
const projectName = $('gitlab_data_collector').first().json.project?.name || 'Unknown Project';

const markdownReport = \`# 🔍 Анализ микросервиса: \${projectName}

**Дата анализа:** \${timestamp}
**Всего проблем:** \${recommendations.summary.totalIssues}
**Критических:** \${recommendations.summary.criticalIssues}

## 📊 Сводка

\${recommendations.summary.aiRecommendations}

## 🚨 Найденные проблемы

\${recommendations.actionItems.map(item => \`
### \${item.category} - \${item.priority}
**Файл:** \${item.file}
**Описание:** \${item.description}
**Рекомендация:** \${item.recommendation || 'См. детальный анализ'}
\`).join('\\n')}

## 💡 Примеры кода

\${recommendations.codeExamples.map((code, index) => \`
### Пример \${index + 1}
\\\`\\\`\\\`java
\${code}
\\\`\\\`\\\`
\`).join('\\n')}

## 📋 Следующие шаги

\${recommendations.nextSteps.map(step => \`- \${step}\`).join('\\n')}

---
*Отчет сгенерирован автоматически AI Agent для анализа микросервисов*
\`;

return [{ 
    json: { 
        report: markdownReport,
        recommendations: recommendations,
        metadata: {
            projectName,
            timestamp,
            totalIssues: recommendations.summary.totalIssues,
            criticalIssues: recommendations.summary.criticalIssues
        }
    } 
}];
`
            },
            "id": "report_generator",
            "name": "Report Generator",
            "type": "n8n-nodes-base.code", 
            "typeVersion": 2,
            "position": [1440, 350]
        },

        # 13. GitLab Comment Creator
        {
            "parameters": {
                "url": "={{ $('gitlab_data_collector').first().json.project.http_url_to_repo }}/api/v4/projects/{{ $('gitlab_data_collector').first().json.project.id }}/merge_requests/{{ $('gitlab_webhook_trigger').first().json.object_attributes.iid }}/notes",
                "authentication": "predefinedCredentialType",
                "nodeCredentialType": "gitlabApi",
                "method": "POST",
                "sendBody": True,
                "bodyParameters": {
                    "parameters": [
                        {
                            "name": "body",
                            "value": "## 🤖 AI Code Review\\n\\n{{ $json.report }}"
                        }
                    ]
                }
            },
            "id": "gitlab_comment",
            "name": "GitLab Comment",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.1, 
            "position": [1640, 250]
        },

        # 14. Slack Notification
        {
            "parameters": {
                "channel": "#development",
                "text": "🔍 Анализ кода завершен",
                "attachments": [
                    {
                        "color": "{{ $json.metadata.criticalIssues > 0 ? 'danger' : 'good' }}",
                        "title": "Результаты анализа: {{ $json.metadata.projectName }}",
                        "text": "Найдено проблем: {{ $json.metadata.totalIssues }} (критических: {{ $json.metadata.criticalIssues }})",
                        "fields": [
                            {
                                "title": "Merge Request",
                                "value": "{{ $('gitlab_webhook_trigger').first().json.object_attributes.url }}",
                                "short": True
                            },
                            {
                                "title": "Время анализа", 
                                "value": "{{ $json.metadata.timestamp }}",
                                "short": True
                            }
                        ]
                    }
                ]
            },
            "id": "slack_notification",
            "name": "Slack Notification",
            "type": "n8n-nodes-base.slack",
            "typeVersion": 1,
            "position": [1640, 350]
        },

        # 15. Email Report
        {
            "parameters": {
                "fromEmail": "ai-agent@your-company.com",
                "toEmail": "{{ $('jira_issue_details').first().json.issues[0].fields.assignee.emailAddress }}",
                "subject": "🔍 AI Code Review: {{ $json.metadata.projectName }}",
                "emailFormat": "html",
                "message": `<h2>Результаты анализа микросервиса</h2>
<p><strong>Проект:</strong> {{ $json.metadata.projectName }}</p>
<p><strong>Время анализа:</strong> {{ $json.metadata.timestamp }}</p>
<p><strong>Всего проблем:</strong> {{ $json.metadata.totalIssues }}</p>
<p><strong>Критических:</strong> {{ $json.metadata.criticalIssues }}</p>

<h3>Детальный отчет:</h3>
<pre>{{ $json.report }}</pre>

<p>Полные результаты доступны в GitLab MR комментариях.</p>`
            },
            "id": "email_report",
            "name": "Email Report", 
            "type": "n8n-nodes-base.emailSend",
            "typeVersion": 2,
            "position": [1640, 450]
        },

        # 16. Workflow Status Logger
        {
            "parameters": {
                "jsCode": `
const results = {
    workflowId: $workflow.id,
    executionId: $execution.id,
    timestamp: new Date().toISOString(),
    status: 'completed',
    projectName: $('report_generator').first().json.metadata.projectName,
    issuesFound: $('report_generator').first().json.metadata.totalIssues,
    criticalIssues: $('report_generator').first().json.metadata.criticalIssues,
    processingTime: Date.now() - $execution.startedAt
};

console.log('AI Agent Analysis Completed:', JSON.stringify(results, null, 2));

return [{ json: results }];
`
            },
            "id": "status_logger",
            "name": "Status Logger",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [1840, 350]
        }
    ],
    
    # Connections между nodes
    "connections": {
        "GitLab Webhook": {
            "main": [
                [
                    {
                        "node": "Event Router",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Jira Webhook": {
            "main": [
                [
                    {
                        "node": "Event Router", 
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Event Router": {
            "main": [
                [
                    {
                        "node": "GitLab Data Collector",
                        "type": "main", 
                        "index": 0
                    },
                    {
                        "node": "Confluence Context",
                        "type": "main",
                        "index": 0
                    },
                    {
                        "node": "Jira Issue Details",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "GitLab Data Collector": {
            "main": [
                [
                    {
                        "node": "Code Analysis",
                        "type": "main",
                        "index": 0
                    },
                    {
                        "node": "Security Scanner (Snyk)",
                        "type": "main", 
                        "index": 0
                    }
                ]
            ]
        },
        "Confluence Context": {
            "main": [
                [
                    {
                        "node": "AI Agent Core (OpenAI)",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Jira Issue Details": {
            "main": [
                [
                    {
                        "node": "AI Agent Core (OpenAI)",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Code Analysis": {
            "main": [
                [
                    {
                        "node": "AI Agent Core (OpenAI)",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Security Scanner (Snyk)": {
            "main": [
                [
                    {
                        "node": "SonarQube Quality Gate", 
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "SonarQube Quality Gate": {
            "main": [
                [
                    {
                        "node": "AI Agent Core (OpenAI)",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "AI Agent Core (OpenAI)": {
            "main": [
                [
                    {
                        "node": "Recommendation Generator",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Recommendation Generator": {
            "main": [
                [
                    {
                        "node": "Report Generator",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Report Generator": {
            "main": [
                [
                    {
                        "node": "GitLab Comment",
                        "type": "main",
                        "index": 0
                    },
                    {
                        "node": "Slack Notification",
                        "type": "main", 
                        "index": 0
                    },
                    {
                        "node": "Email Report",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "GitLab Comment": {
            "main": [
                [
                    {
                        "node": "Status Logger",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Slack Notification": {
            "main": [
                [
                    {
                        "node": "Status Logger",
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        },
        "Email Report": {
            "main": [
                [
                    {
                        "node": "Status Logger", 
                        "type": "main",
                        "index": 0
                    }
                ]
            ]
        }
    },
    
    # Метаданные workflow
    "active": True,
    "settings": {
        "executionOrder": "v1",
        "saveManualExecutions": True,
        "callerPolicy": "workflowsFromSameOwner",
        "errorWorkflow": "error-handler-workflow"
    },
    "staticData": {},
    "meta": {
        "templateCredsSetupCompleted": False
    },
    "pinData": {},
    "versionId": "1.0.0",
    "tags": [
        {"id": "microservices"},
        {"id": "spring-boot"}, 
        {"id": "code-analysis"},
        {"id": "ai-agent"}
    ]
}

# Сохраняем JSON в файл
with open('n8n_ai_agent_microservices.json', 'w', encoding='utf-8') as f:
    json.dump(n8n_workflow, f, indent=2, ensure_ascii=False)

print("✅ n8n Workflow JSON создан успешно!")
print(f"📁 Файл: n8n_ai_agent_microservices.json")
print(f"📊 Количество nodes: {len(n8n_workflow['nodes'])}")
print(f"🔗 Количество connections: {len(n8n_workflow['connections'])}")

# Показываем структуру workflow
print("\n🔄 Структура workflow:")
for i, node in enumerate(n8n_workflow['nodes'], 1):
    print(f"{i:2d}. {node['name']:25} ({node['type'].split('.')[-1]})")

print(f"\n📏 Размер JSON файла: {len(json.dumps(n8n_workflow, ensure_ascii=False))} символов")