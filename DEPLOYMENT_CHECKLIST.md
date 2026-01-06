# SSSP Deployment Checklist

Use this checklist to ensure all steps are completed before and during deployment.

## Pre-Deployment

### Environment Setup
- [ ] Python 3.8+ installed
- [ ] Virtual environment created (optional but recommended)
- [ ] Dependencies installed (`pip install -r backend/requirements.txt`)
- [ ] Environment variables configured (`.env` file created)
- [ ] `DATABASE_URL` set in environment

### Database Setup
- [ ] PostgreSQL database provisioned
- [ ] Database accessible from application server
- [ ] Database schema deployed (`database/schema.sql`)
- [ ] Seed data loaded (`database/seed.sql`)
- [ ] Database connection tested

### Validation
- [ ] Run `python3 scripts/validate_setup.py` - all checks pass
- [ ] Run `python3 scripts/check_syntax.py` - no syntax errors
- [ ] Verify asset files exist in `assets/` directory
- [ ] Verify content blocks exist in `text content/content-blocks/`

## Deployment Steps

### Step 1: Database Deployment
```bash
# Deploy schema
psql $DATABASE_URL < database/schema.sql

# Deploy seed data
psql $DATABASE_URL < database/seed.sql

# Verify
psql $DATABASE_URL -c "SELECT COUNT(*) FROM aircraft;"
# Should return: 1
```

### Step 2: Test Ingestion
```bash
# Run test ingestion (ATA 21 only)
python3 scripts/run_test_ingestion.py

# Verify results
# - Check for errors in output
# - Verify data in database
```

### Step 3: Full Ingestion (After Test Success)
```bash
# Run full ingestion
python3 scripts/run_full_ingestion.py

# Verify results
# - Check final counts match expectations
# - Verify no critical errors
```

### Step 4: API Server
```bash
# Start API server
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/synoptics/list?limit=5
curl http://localhost:8000/ingestion/status
```

## Post-Deployment Verification

### API Endpoints
- [ ] `GET /` returns API information
- [ ] `GET /health` returns healthy status
- [ ] `GET /synoptics/list` returns synoptic list
- [ ] `GET /synoptics/{id}` returns synoptic with SVG
- [ ] `GET /ingestion/status` returns correct counts

### Data Verification
- [ ] Synoptics count matches expected (~322)
- [ ] Photos count matches expected (~2,850)
- [ ] Content blocks count matches expected (~3,626)
- [ ] Systems created correctly
- [ ] Components linked to synoptics

### Performance Checks
- [ ] API response times < 300ms (for list endpoints)
- [ ] SVG retrieval works correctly
- [ ] Database queries perform well
- [ ] No memory leaks during ingestion

## Production Considerations

### Security
- [ ] CORS configured properly (not `allow_origins=["*"]`)
- [ ] Environment variables secured
- [ ] Database credentials protected
- [ ] API rate limiting considered (Phase 1)

### Monitoring
- [ ] Error logging configured
- [ ] Health check endpoint monitored
- [ ] Database connection pool sized correctly
- [ ] Storage quota monitored

### Backup & Recovery
- [ ] Database backups configured
- [ ] Storage backups configured (if applicable)
- [ ] Recovery procedures documented

## Troubleshooting

### Common Issues

**Database Connection Failed**
- Verify DATABASE_URL format
- Check network/firewall settings
- Verify database is running
- Check credentials

**Ingestion Errors**
- Check file permissions
- Verify asset files exist
- Check database has space
- Review error logs

**API Not Responding**
- Check server is running
- Verify port is accessible
- Check for errors in logs
- Verify dependencies installed

**Import Errors**
- Activate virtual environment
- Reinstall dependencies
- Check Python version
- Verify PYTHONPATH

## Rollback Plan

If deployment fails:
1. Stop API server
2. Review error logs
3. Fix identified issues
4. Re-run validation
5. Re-attempt deployment

## Success Criteria

Deployment is successful when:
- ✅ All validation checks pass
- ✅ Test ingestion completes without errors
- ✅ Full ingestion completes successfully
- ✅ All API endpoints respond correctly
- ✅ Data counts match expectations
- ✅ Performance meets requirements

## Next Steps After Deployment

1. **Phase 1**: Implement authentication
   - Stack Auth integration
   - JWT validation
   - RLS context
   - Subscription system

2. **Phase 2**: Build frontend
   - Next.js setup
   - Dashboard
   - Systems browser
   - Synoptic viewer

3. **Phase 3**: Interactive features
   - SVG viewer
   - Component selection
   - Content display

4. **Phase 4**: Production optimization
   - Caching (Redis)
   - CDN integration
   - Performance tuning
   - Security hardening

---

**Last Updated**: January 6, 2025
**Status**: Ready for Deployment
