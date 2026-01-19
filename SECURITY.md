# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability, please report it responsibly:

1. **Do not** open a public issue
2. Use [GitHub Security Advisories](https://github.com/mikhailesemchik-ui/ai-business-knowledge-assistant/security/advisories/new) to report privately
3. Include steps to reproduce if possible
4. Allow reasonable time for a fix before disclosure

## Security Practices

This project follows security best practices:

- **Secrets Management**: API keys and credentials are stored in environment variables, never in code
- **Input Validation**: All user input is validated using Pydantic models
- **File Type Restrictions**: Only allowed document types (PDF, DOCX, TXT, MD) can be uploaded
- **Parameterized Queries**: Database operations use parameterized queries to prevent SQL injection
- **Dependency Updates**: Dependencies are regularly updated to patch known vulnerabilities

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| latest  | Yes                |

## Known Limitations

For production deployments, consider implementing:

- Authentication and authorization
- Rate limiting
- HTTPS/TLS encryption
- File size limits
- Request logging and monitoring
