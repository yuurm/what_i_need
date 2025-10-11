# Создаем дополнительный JSON файл с конфигурацией credentials для n8n
credentials_config = {
    "credentials": [
        {
            "name": "GitLab API",
            "type": "gitlabApi",
            "data": {
                "server": "https://gitlab.your-company.com",
                "accessToken": "YOUR_GITLAB_ACCESS_TOKEN"
            },
            "description": "GitLab API credentials для доступа к репозиториям и MR"
        },
        {
            "name": "Confluence API", 
            "type": "confluenceApi",
            "data": {
                "url": "https://your-company.atlassian.net/wiki",
                "email": "your-email@company.com",
                "apiToken": "YOUR_CONFLUENCE_API_TOKEN"
            },
            "description": "Confluence API для доступа к документации проекта"
        },
        {
            "name": "Jira API",
            "type": "jiraApi", 
            "data": {
                "domain": "https://your-company.atlassian.net",
                "email": "your-email@company.com",
                "apiToken": "YOUR_JIRA_API_TOKEN"
            },
            "description": "Jira API для получения задач и контекста"
        },
        {
            "name": "OpenAI API",
            "type": "openAi",
            "data": {
                "apiKey": "YOUR_OPENAI_API_KEY"
            },
            "description": "OpenAI API для AI анализа кода"
        },
        {
            "name": "Snyk API",
            "type": "snykApi",
            "data": {
                "apiToken": "YOUR_SNYK_API_TOKEN"
            },
            "description": "Snyk API для сканирования уязвимостей"
        },
        {
            "name": "SonarQube API",
            "type": "sonarQubeApi",
            "data": {
                "url": "https://sonarqube.your-company.com",
                "token": "YOUR_SONARQUBE_TOKEN"
            },
            "description": "SonarQube API для анализа качества кода"
        },
        {
            "name": "Slack Webhook",
            "type": "slack",
            "data": {
                "accessToken": "YOUR_SLACK_BOT_TOKEN"
            },
            "description": "Slack Bot Token для отправки уведомлений"
        }
    ]
}

# Создаем инструкцию по настройке workflow
setup_instructions = {
    "title": "Инструкция по настройке n8n AI Agent для микросервисов",
    "steps": [
        {
            "step": 1,
            "title": "Импорт workflow в n8n",
            "description": "Скопируйте содержимое файла n8n_ai_agent_microservices.json и импортируйте в n8n через меню Import from JSON"
        },
        {
            "step": 2,
            "title": "Настройка credentials",
            "details": [
                "GitLab API: Создайте Personal Access Token с правами api, read_api, read_repository",
                "Confluence API: Создайте API Token в настройках Atlassian аккаунта",  
                "Jira API: Используйте тот же API Token что и для Confluence",
                "OpenAI API: Получите API ключ на platform.openai.com",
                "Snyk API: Зарегистрируйтесь на snyk.io и получите API token",
                "SonarQube API: Создайте user token в SonarQube настройках",
                "Slack: Создайте Slack Bot и получите Bot User OAuth Token"
            ]
        },
        {
            "step": 3,
            "title": "Настройка webhooks",
            "details": [
                "GitLab: Добавьте webhook URL в настройки проекта/группы",
                "Jira: Настройте webhook для событий issue updated/created",
                "Убедитесь что webhook URLs доступны из внешних систем"
            ]
        },
        {
            "step": 4,
            "title": "Конфигурация параметров",
            "details": [
                "Обновите URL домены для ваших систем (GitLab, Confluence, Jira, SonarQube)",
                "Настройте каналы Slack для уведомлений",
                "Проверьте email настройки для отправки отчетов",
                "Адаптируйте логику анализа кода под ваши стандарты"
            ]
        },
        {
            "step": 5,
            "title": "Тестирование",
            "details": [
                "Активируйте workflow в n8n",
                "Создайте тестовый merge request в GitLab",
                "Проверьте выполнение всех этапов workflow",
                "Убедитесь в получении уведомлений и комментариев"
            ]
        }
    ],
    "customization_options": [
        "Добавьте дополнительные правила анализа кода в Code Analysis node",
        "Интегрируйте другие инструменты безопасности (OWASP, Checkmarx)",
        "Настройте кастомные промпты для AI анализа под специфику проектов",
        "Добавьте интеграцию с системами мониторинга (Prometheus, Grafana)",
        "Расширьте отчетность дополнительными метриками"
    ]
}

# Создаем файл с переменными окружения
env_template = """# n8n AI Agent Environment Variables Template
# Скопируйте в файл .env и заполните реальными значениями

# GitLab Configuration
GITLAB_URL=https://gitlab.your-company.com
GITLAB_ACCESS_TOKEN=your_gitlab_access_token

# Atlassian Configuration  
ATLASSIAN_URL=https://your-company.atlassian.net
ATLASSIAN_EMAIL=your-email@company.com
ATLASSIAN_API_TOKEN=your_atlassian_api_token

# AI Configuration
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4

# Security Tools
SNYK_API_TOKEN=your_snyk_api_token
SONARQUBE_URL=https://sonarqube.your-company.com
SONARQUBE_TOKEN=your_sonarqube_token

# Notification Configuration
SLACK_BOT_TOKEN=xoxb-your-slack-bot-token
SLACK_CHANNEL=#development
EMAIL_FROM=ai-agent@your-company.com

# n8n Configuration
N8N_WEBHOOK_BASE_URL=https://your-n8n-instance.com/webhook
N8N_BASIC_AUTH_ACTIVE=true
N8N_BASIC_AUTH_USER=admin
N8N_BASIC_AUTH_PASSWORD=your_secure_password

# Optional: Custom Analysis Rules
ENABLE_CUSTOM_RULES=true
MAX_ANALYSIS_TIME=300
CRITICAL_SEVERITY_THRESHOLD=1
"""

# Сохраняем файлы
with open('n8n_credentials_config.json', 'w', encoding='utf-8') as f:
    json.dump(credentials_config, f, indent=2, ensure_ascii=False)

with open('n8n_setup_instructions.json', 'w', encoding='utf-8') as f:
    json.dump(setup_instructions, f, indent=2, ensure_ascii=False)

with open('n8n_env_template.env', 'w', encoding='utf-8') as f:
    f.write(env_template)

print("📦 Созданы дополнительные файлы конфигурации:")
print("  📄 n8n_credentials_config.json - Настройки credentials")
print("  📋 n8n_setup_instructions.json - Инструкция по настройке")
print("  🔧 n8n_env_template.env - Шаблон переменных окружения")

# Показываем краткую инструкцию
print("\n🚀 Быстрый старт:")
print("1. Импортируйте n8n_ai_agent_microservices.json в n8n")
print("2. Настройте credentials согласно n8n_credentials_config.json")
print("3. Скопируйте и заполните n8n_env_template.env")
print("4. Следуйте подробной инструкции из n8n_setup_instructions.json")
print("5. Активируйте workflow и протестируйте")