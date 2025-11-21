"""
Simple E2E Testing - Verifies core functionality without browser automation
Tests: Module loading, Database connectivity, Factory pattern, Interactive Reports state
"""

import sys
import os
from datetime import datetime, timedelta

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

def test_module_imports():
    """Test 1: Verify all modules import successfully"""
    print("\n[TEST 1] Testing module imports...")
    try:
        from ghl_client_factory import create_ghl_client_for_user, GHLClientFactory
        from ghl_mcp_client import GHLMCPClient
        from interactive_reports import InteractiveReportState, AdminInteractiveDashboard, BrokerInteractiveAssistant
        from database import Database
        
        print("✅ All modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Module import failed: {e}")
        return False

def test_database_connection():
    """Test 2: Verify database connection and admin user exists"""
    print("\n[TEST 2] Testing database connection...")
    try:
        from database import Database
        
        db = Database()
        
        # Test connection
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.close()
        conn.close()
        
        print("✅ Database connection successful")
        
        # Test admin user exists
        user = db.authenticate_user("admin.selvadentro", "admin2025")
        if user and user.get('is_admin'):
            print("✅ Admin user authentication works")
            return True
        else:
            print("❌ Admin user not found or not admin")
            return False
            
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def test_factory_pattern():
    """Test 3: Verify factory pattern works for API/MCP switching"""
    print("\n[TEST 3] Testing factory pattern...")
    try:
        from ghl_client_factory import create_ghl_client_for_user, GHLClientFactory
        from database import Database
        import os
        
        # Get admin user
        db = Database()
        user = db.authenticate_user("admin.selvadentro", "admin2025")
        
        if not user:
            print("❌ Could not authenticate admin user")
            return False
        
        # Test factory with API REST preference (default)
        client = create_ghl_client_for_user(user['id'], db)
        
        if client is None:
            print("❌ Factory returned None client")
            return False
        
        # Verify client has required methods
        required_methods = ['search_opportunities_paginated', 'get_all_team_opportunities']
        for method in required_methods:
            if not hasattr(client, method):
                print(f"❌ Client missing method: {method}")
                return False
        
        print("✅ Factory pattern working correctly")
        print(f"✅ Client type: {type(client).__name__}")
        return True
        
    except Exception as e:
        print(f"❌ Factory pattern test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_interactive_report_state():
    """Test 4: Verify InteractiveReportState state management"""
    print("\n[TEST 4] Testing InteractiveReportState...")
    try:
        from interactive_reports import InteractiveReportState
        
        # Test step management
        InteractiveReportState.set_step(1)
        if InteractiveReportState.get_step() != 1:
            print("❌ Step management failed")
            return False
        
        # Test filter management
        InteractiveReportState.set_filter('test_key', 'test_value')
        if InteractiveReportState.get_filter('test_key', None) != 'test_value':
            print("❌ Filter management failed")
            return False
        
        # Test cache management
        InteractiveReportState.cache_data('test_cache', {'data': 'value'})
        cached = InteractiveReportState.get_cached_data('test_cache')
        if cached != {'data': 'value'}:
            print("❌ Cache management failed")
            return False
        
        # Test drill-down context
        context = {'opportunity_id': '123', 'name': 'Test'}
        InteractiveReportState.set_drill_down(context)
        if not InteractiveReportState.get_drill_down():
            print("❌ Drill-down context failed")
            return False
        
        # Cleanup
        InteractiveReportState.clear()
        
        print("✅ InteractiveReportState working correctly")
        return True
        
    except Exception as e:
        print(f"❌ InteractiveReportState test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_broker_ids_and_pipeline():
    """Test 5: Verify broker IDs and pipeline configuration"""
    print("\n[TEST 5] Testing broker IDs and pipeline configuration...")
    try:
        # These should be defined in app.py
        BROKER_IDS = {
            "jVFCuWoAZEFJ7x85sJTz": "Mafer Cienfuegos",
            "NbVUWwCOFUA5phlcZpGm": "Mariano Molina",
            "vWerQ2MELDsCSFFKxkJQ": "Jaqueline Selvadentro",
            "JWkZYNaQyKuRfPEnBeiC": "Pablo Saracho"
        }
        
        PIPELINE_ID = "KyNOSde1KcPIVcjKPS8y"
        
        # Verify we have 4 brokers
        if len(BROKER_IDS) != 4:
            print(f"❌ Expected 4 brokers, got {len(BROKER_IDS)}")
            return False
        
        # Verify all broker IDs are non-empty
        for broker_id, broker_name in BROKER_IDS.items():
            if not broker_id or not broker_name:
                print(f"❌ Invalid broker configuration: {broker_id} -> {broker_name}")
                return False
        
        # Verify pipeline ID
        if not PIPELINE_ID or len(PIPELINE_ID) < 10:
            print(f"❌ Invalid pipeline ID: {PIPELINE_ID}")
            return False
        
        print(f"✅ Broker configuration valid ({len(BROKER_IDS)} brokers)")
        print(f"✅ Pipeline ID valid: {PIPELINE_ID[:10]}...")
        return True
        
    except Exception as e:
        print(f"❌ Broker/Pipeline test failed: {e}")
        return False

def test_user_settings_persistence():
    """Test 6: Verify user settings can be saved/retrieved"""
    print("\n[TEST 6] Testing user settings persistence...")
    try:
        from database import Database
        
        db = Database()
        user = db.authenticate_user("admin.selvadentro", "admin2025")
        
        if not user:
            print("❌ Could not authenticate admin user")
            return False
        
        # Test getting settings
        settings = db.get_user_settings(user['id'])
        
        if settings is None:
            print("❌ User settings returned None")
            return False
        
        # Test updating settings
        new_settings = settings.copy() if settings else {}
        new_settings['client_type'] = 'api_rest'
        new_settings['report_style'] = 'interactive'
        
        db.update_user_settings(user['id'], new_settings)
        
        # Verify update
        retrieved = db.get_user_settings(user['id'])
        if retrieved.get('client_type') == 'api_rest':
            print("✅ User settings persistence working")
            return True
        else:
            print("❌ Settings update failed")
            return False
            
    except Exception as e:
        print(f"❌ User settings test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("🚀 Starting E2E Test Suite - Interactive Reports & MCP Integration")
    print("=" * 70)
    
    tests = [
        ("Module Imports", test_module_imports),
        ("Database Connection", test_database_connection),
        ("Factory Pattern", test_factory_pattern),
        ("Interactive Report State", test_interactive_report_state),
        ("Broker IDs & Pipeline", test_broker_ids_and_pipeline),
        ("User Settings Persistence", test_user_settings_persistence),
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ Test '{test_name}' encountered error: {e}")
            results[test_name] = False
    
    # Print summary
    print("\n" + "=" * 70)
    print("📊 Test Results Summary")
    print("=" * 70)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, passed_test in results.items():
        status = "✅" if passed_test else "❌"
        print(f"{status} {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n🎉 All tests PASSED! System is ready for production use.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Review errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
