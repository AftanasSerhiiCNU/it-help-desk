workspace "IT Help Desk" "A system for submitting and processing technical support tickets." {

    model {
        employee = person "Employee" "Submits, tracks and closes technical support tickets."
        supportEngineer = person "SupportEngineer" "Browses, assigns and resolves technical support tickets."

        helpDesk = softwareSystem "IT Help Desk" "Manages technical support tickets and their life cycle." {
            webApp = container "WebApp" "Provides a user interface for employees and support engineers." "HTML, CSS, JavaScript" "Browser"
            api = container "API" "Processes requests, enforces business rules and manages the ticket life cycle." "Python, Flask"
            database = container "Database" "Stores employees, support engineers, tickets, categories and resolutions." "SQLite" "Database"
        }

        emailService = softwareSystem "EmailService" "Delivers email notifications about ticket creation, resolution and closure." "External"

        employee -> webApp "Submits, tracks and closes tickets"
        supportEngineer -> webApp "Browses, assigns and resolves tickets"
        webApp -> api "Submits requests and retrieves ticket information" "JSON/HTTP"
        api -> database "Reads and writes ticket data" "SQL"
        api -> emailService "Sends ticket notifications through" "SMTP"
    }

    views {
        systemContext helpDesk "context" {
            include *
            autolayout tb
        }
        container helpDesk "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
