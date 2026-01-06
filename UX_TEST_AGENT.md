# UX Test Agent

The User Experience Test Agent simulates real user interactions with the SSSP API to validate user experience, performance, and data quality.

## Features

- **User Journey Testing**: Simulates complete user workflows (browse → filter → view)
- **Performance Validation**: Measures response times and identifies slow endpoints
- **Data Quality Checks**: Validates response structure and content
- **Error Handling**: Tests error scenarios and edge cases
- **Comprehensive Reporting**: Generates detailed JSON reports with test results

## Usage

### Basic Usage

```bash
# Run with default settings (http://localhost:8000)
python scripts/ux_test_agent.py

# Run with custom API URL
python scripts/ux_test_agent.py --base-url http://localhost:3000

# Run with verbose output
python scripts/ux_test_agent.py --verbose

# Save report to specific file
python scripts/ux_test_agent.py --output my_report.json
```

### Using Virtual Environment

```bash
# Activate virtual environment
source venv/bin/activate

# Run the agent
python scripts/ux_test_agent.py --verbose
```

### Environment Variables

You can set the API base URL via environment variable:

```bash
export API_BASE_URL=http://localhost:8000
python scripts/ux_test_agent.py
```

## Test Scenarios

The agent runs the following test scenarios:

1. **Health Check** - Validates API is responding
2. **Root Endpoint** - Tests root endpoint structure
3. **List Synoptics** - Tests browsing synoptics with pagination
4. **Filter by ATA Chapter** - Tests filtering functionality
5. **Pagination** - Validates pagination works correctly
6. **Get Synoptic Detail** - Tests viewing individual synoptic with SVG
7. **Invalid Synoptic ID** - Tests error handling
8. **Ingestion Status** - Tests status endpoint
9. **User Journey** - Complete end-to-end user workflow

## Performance Thresholds

- **List Endpoints**: Should respond in < 500ms
- **Detail Endpoints**: Should respond in < 1000ms
- **User Journeys**: Should complete in < 2000ms

Tests that exceed these thresholds will be marked with warnings but will still pass.

## Output

### Console Output

The agent prints a summary to the console:

```
============================================================
UX TEST AGENT SUMMARY
============================================================
Total Tests: 9
✅ Passed: 8
❌ Failed: 1
⚠️  Warnings: 2

Performance:
  Average: 245.32ms
  Min: 12.45ms
  Max: 1234.56ms
  Total: 2207.88ms
============================================================
```

### JSON Report

A detailed JSON report is saved automatically with timestamp:

```
ux_test_report_20240115_143022.json
```

The report includes:
- Test results with durations
- Performance statistics
- Detailed error messages
- Data quality validation results

## Integration with Test Suite

The UX test agent can also be run as part of the pytest test suite:

```bash
# Run all tests including UX agent tests
pytest tests/test_ux_agent.py -v

# Run with coverage
pytest tests/test_ux_agent.py --cov=scripts.ux_test_agent
```

## Example Output

```
[14:30:22] [INFO] Starting UX Test Agent
[14:30:22] [INFO] Testing API at: http://localhost:8000
[14:30:22] [INFO] ✅ Health Check (12.45ms)
[14:30:22] [INFO] ✅ Root Endpoint (15.23ms)
[14:30:23] [INFO] ✅ List Synoptics (234.56ms)
[14:30:23] [WARNING] ⚠️  Filter by ATA Chapter (21) (warning)
[14:30:24] [INFO] ✅ Get Synoptic Detail (456.78ms)
[14:30:24] [INFO] ✅ User Journey: Browse and View (1234.56ms)

============================================================
UX TEST AGENT SUMMARY
============================================================
Total Tests: 9
✅ Passed: 8
❌ Failed: 1
⚠️  Warnings: 2
============================================================
```

## CI/CD Integration

The agent can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run UX Tests
  run: |
    source venv/bin/activate
    python scripts/ux_test_agent.py --base-url ${{ env.API_URL }} --output ux_report.json
    
- name: Upload Test Report
  uses: actions/upload-artifact@v2
  with:
    name: ux-test-report
    path: ux_report.json
```

## Exit Codes

- `0`: All tests passed (warnings are allowed)
- `1`: One or more tests failed

This allows the agent to be used in automated testing pipelines.
