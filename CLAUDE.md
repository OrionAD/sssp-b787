# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains the **Smart Synoptic Systems Platform (SSSP)** documentation for Boeing 787 technical content management. The SSSP is a microservices-based, API-first, cloud-native architecture designed to handle complex aviation technical documentation.

### Key Project Details:
- **Project Name:** Smart Synoptic Systems Platform (SSSP)
- **Aircraft Model:** Boeing 787 (B787)
- **Content Scope:** 3,626+ content blocks, 322+ SVGs, 2,850+ photos across 189+ ATA systems
- **Architecture:** Microservices (Next.js frontend, Node.js backend services)
- **Database:** PostgreSQL with Row-Level Security (RLS)
- **Technology Stack:** Next.js, React 18, TypeScript, PostgreSQL, Redis, AWS services

## Codebase Structure

```
/
├── assets/                          # SVG and image assets (864MB total)
│   └── synoptic/cleaned/            # 322 cleaned SVG files
├── text content/                    # JSON content blocks
│   └── content-blocks/              # 3,626 content block JSON files
├── 01_SSSP_DATA_INGESTION_STRATEGY.txt  # Data ingestion strategy
├── 02_SSSP_TRD.txt                  # Technical Requirements Document
├── 03_SSSP_ARCHITECTURE_ADDENDUM.txt # Architecture decisions
├── 04_SSSP_ARCHITECTURE.mermaid      # Architecture diagram
├── SSSP_DATA_VALIDATION_FIXES.md    # Schema fixes changelog
├── DATA_VALIDATION_REPORT.md        # Data audit results
├── FILE_INDEX.md                    # Complete file index
└── README.md                        # Project documentation
```

## Development Environment Setup

### Prerequisites
- Node.js 18+ (for frontend development)
- PostgreSQL 14+ (with RLS extension)
- Redis 6+ (for caching)
- AWS CLI (for cloud services)

### Common Commands

#### Data Validation
```bash
# Validate content block JSON files
find "text content/content-blocks" -name "*.json" -exec jq empty {} + 2>&1 | head -20

# Count content blocks by type
find "text content/content-blocks" -name "*.json" -exec jq -r '.type' {} + | sort | uniq -c

# Count content blocks by mode
find "text content/content-blocks" -name "*.json" -exec jq -r '.mode' {} + | sort | uniq -c
```

#### Documentation Generation
```bash
# Generate architecture diagram from mermaid
mmdc -i 04_SSSP_ARCHITECTURE.mermaid -o architecture.png

# Update file index
find . -type f -name "*.json" -o -name "*.svg" -o -name "*.jpg" -o -name "*.png" > FILE_INDEX.txt
```

## Architecture Overview

### System Components

1. **Client Layer**: Next.js frontend with React 18, TypeScript, SVG rendering engine
2. **API Gateway**: Kong/AWS API Gateway with JWT validation, rate limiting
3. **Microservices**:
   - Auth Service (login, registration, JWT management)
   - Subscription Service (plans, entitlement, payments)
   - Content Service (aircraft hierarchy, ATA navigation, synoptic metadata)
   - Asset Service (SVG/photo delivery, CDN integration)
4. **Data Layer**: PostgreSQL (RLS), Redis (caching), S3 (asset storage)

### Key Technical Features

- **Multi-tenancy**: Row-Level Security (RLS) for tenant isolation
- **Security**: JWT lifecycle management, CSRF protection, audit logging
- **Performance**: Response time SLAs, caching strategies, CDN integration
- **Compliance**: GDPR, aviation data regulations, encryption standards

## Data Model

### Content Block Structure
```json
{
  "id": "string",
  "type": "component-description|mode-logic|reference|system-operation|intro|fault-logic|inspection",
  "mode": "maintain|operate|explore|understand",
  "ata_chapter": "string",
  "system": "string",
  "content": "string",
  "metadata": {}
}
```

### Content Statistics
- **Content Blocks**: 3,626 (component-description: 47.7%, mode-logic: 21.9%)
- **SVG Files**: 322 (~864MB)
- **Photos**: ~2,850 (~864MB)
- **ATA Systems**: 189+ across 40+ chapters

## Important Documentation Files

### 1. 02_SSSP_TRD.txt
**Technical Requirements Document** - Complete implementation specifications:
- System architecture and technology stack
- Database schema definitions
- API specifications (OpenAPI/Swagger)
- Security requirements (OWASP Top 10)
- Development guidelines (ESLint, TypeScript config)

### 2. 03_SSSP_ARCHITECTURE_ADDENDUM.txt
**Architecture Addendum** - Critical architectural decisions:
- Multi-tenancy with Row-Level Security (RLS)
- Security architecture (JWT, CSRF, encryption)
- Performance verification and SLA budgets
- API contract specification and versioning

### 3. SSSP_DATA_VALIDATION_FIXES.md
**Data Validation Fixes** - Schema updates and migration readiness:
- Mode field CHECK constraint fixes
- Type field documentation and validation
- Components table constraint updates
- Migration verification commands

## Development Guidelines

### Database Schema Validation
```sql
-- Validate mode field constraints
SELECT DISTINCT mode FROM content_blocks;

-- Validate type field constraints
SELECT DISTINCT type FROM content_blocks;

-- Check RLS policies
SELECT * FROM pg_policies WHERE schemaname = 'public';
```

### Content Validation
```bash
# Validate all JSON content blocks
for file in text content/content-blocks/*.json; do
  if ! jq empty "$file" 2>/dev/null; then
    echo "Invalid JSON: $file"
  fi
done
```

## Testing Strategy

### Test Categories
1. **Unit Tests**: Individual components and utilities
2. **Integration Tests**: Service-to-service communication
3. **E2E Tests**: User journey validation
4. **Performance Tests**: Response time SLAs
5. **Security Tests**: Penetration testing, OWASP Top 10

### Test Execution
```bash
# Run all tests
npm test

# Run specific test suite
npm test -- --testPathPattern=auth

# Run with coverage
npm test -- --coverage
```

## Deployment Process

### CI/CD Pipeline
1. **Build**: `npm run build` (frontend and services)
2. **Test**: `npm test` (all test suites)
3. **Lint**: `npm run lint` (ESLint, TypeScript checks)
4. **Deploy**: `npm run deploy` (AWS deployment)

### Environment Configuration
```bash
# Set environment variables
cp .env.example .env

# Update configuration
nano .env
```

## Troubleshooting

### Common Issues

1. **Schema Validation Errors**: Check `SSSP_DATA_VALIDATION_FIXES.md` for constraint updates
2. **SVG Rendering Issues**: Verify SVG file structure in `assets/synoptic/cleaned/`
3. **Authentication Problems**: Validate JWT configuration in Auth Service
4. **Performance Bottlenecks**: Review caching strategy and CDN configuration

### Debugging Commands
```bash
# Check PostgreSQL RLS policies
psql -c "SELECT * FROM pg_policies;"

# Monitor Redis cache
redis-cli monitor

# Test API endpoints
curl -H "Authorization: Bearer <token>" https://api.sssp.com/content
```

## Important Notes

- **Schema Updates**: All schema changes must be validated against actual data (see validation reports)
- **Security Compliance**: Follow OWASP Top 10 and aviation industry security standards
- **Performance SLAs**: Maintain response times under 300ms for critical endpoints
- **Multi-tenancy**: Ensure all queries respect Row-Level Security policies