#!/usr/bin/env python3
"""
Backend API Testing for Style Evaluator App
Tests all API endpoints with comprehensive scenarios
"""

import requests
import json
import base64
from typing import Dict, Optional

# Backend URL from environment
BACKEND_URL = "https://apparel-rate.preview.emergentagent.com/api"

# Test credentials
TEST_EMAIL = "backend-test@test.com"
TEST_PASSWORD = "testpass123"
TEST_NAME = "Backend Tester"

# Global variables to store test data
auth_token: Optional[str] = None
user_id: Optional[str] = None
custom_brand_id: Optional[str] = None
clothing_item_id: Optional[str] = None
outfit_id: Optional[str] = None

# Test results tracking
test_results = {
    "passed": 0,
    "failed": 0,
    "errors": []
}


def log_test(test_name: str, passed: bool, message: str = ""):
    """Log test result"""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if message:
        print(f"   {message}")
    
    if passed:
        test_results["passed"] += 1
    else:
        test_results["failed"] += 1
        test_results["errors"].append(f"{test_name}: {message}")


def create_sample_image_base64() -> str:
    """Create a small sample base64 image (1x1 pixel PNG)"""
    # Minimal PNG image data
    png_data = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
    return base64.b64encode(png_data).decode('utf-8')


# ==================== TEST 1: REGISTER NEW USER ====================
def test_register():
    """Test user registration"""
    global auth_token, user_id
    
    print("\n" + "="*60)
    print("TEST 1: User Registration")
    print("="*60)
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/auth/register",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD,
                "name": TEST_NAME
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user" in data:
                auth_token = data["access_token"]
                user_id = data["user"]["id"]
                log_test("Register new user", True, f"User ID: {user_id}")
            else:
                log_test("Register new user", False, "Missing access_token or user in response")
        elif response.status_code == 400 and "already registered" in response.text.lower():
            # User already exists, try to login instead
            print("   User already exists, will login instead")
            test_login()
        else:
            log_test("Register new user", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Register new user", False, f"Exception: {str(e)}")


# ==================== TEST 2: LOGIN ====================
def test_login():
    """Test user login"""
    global auth_token, user_id
    
    print("\n" + "="*60)
    print("TEST 2: User Login")
    print("="*60)
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/auth/login",
            json={
                "email": TEST_EMAIL,
                "password": TEST_PASSWORD
            },
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user" in data:
                auth_token = data["access_token"]
                user_id = data["user"]["id"]
                log_test("Login with credentials", True, f"Token received, User ID: {user_id}")
            else:
                log_test("Login with credentials", False, "Missing access_token or user in response")
        else:
            log_test("Login with credentials", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Login with credentials", False, f"Exception: {str(e)}")


# ==================== TEST 3: GET BRANDS ====================
def test_get_brands():
    """Test getting list of brands"""
    global custom_brand_id
    
    print("\n" + "="*60)
    print("TEST 3: Get Brands List")
    print("="*60)
    
    if not auth_token:
        log_test("Get brands list", False, "No auth token available")
        return
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/brands",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            brands = response.json()
            if isinstance(brands, list):
                # Check for default brands (should have 22 default brands)
                brand_count = len(brands)
                if brand_count >= 22:
                    log_test("Get brands list", True, f"Found {brand_count} brands (expected at least 22 default brands)")
                else:
                    log_test("Get brands list", False, f"Only {brand_count} brands found, expected at least 22")
            else:
                log_test("Get brands list", False, "Response is not a list")
        else:
            log_test("Get brands list", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Get brands list", False, f"Exception: {str(e)}")


# ==================== TEST 4: ADD CUSTOM BRAND ====================
def test_add_custom_brand():
    """Test adding a custom brand"""
    global custom_brand_id
    
    print("\n" + "="*60)
    print("TEST 4: Add Custom Brand")
    print("="*60)
    
    if not auth_token:
        log_test("Add custom brand", False, "No auth token available")
        return
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/brands",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"name": "My Custom Brand"},
            timeout=10
        )
        
        if response.status_code == 200:
            brand = response.json()
            if "id" in brand and "name" in brand:
                custom_brand_id = brand["id"]
                log_test("Add custom brand", True, f"Brand ID: {custom_brand_id}, Name: {brand['name']}")
            else:
                log_test("Add custom brand", False, "Missing id or name in response")
        elif response.status_code == 400 and "existe déjà" in response.text:
            # Brand already exists, get it from the list
            print("   Brand already exists, fetching from list")
            brands_response = requests.get(
                f"{BACKEND_URL}/brands",
                headers={"Authorization": f"Bearer {auth_token}"},
                timeout=10
            )
            if brands_response.status_code == 200:
                brands = brands_response.json()
                for brand in brands:
                    if brand["name"] == "My Custom Brand":
                        custom_brand_id = brand["id"]
                        log_test("Add custom brand", True, f"Brand already exists, ID: {custom_brand_id}")
                        break
        else:
            log_test("Add custom brand", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Add custom brand", False, f"Exception: {str(e)}")


# ==================== TEST 5: ADD DUPLICATE BRAND ====================
def test_add_duplicate_brand():
    """Test adding a duplicate brand (should fail)"""
    
    print("\n" + "="*60)
    print("TEST 5: Add Duplicate Brand (Should Fail)")
    print("="*60)
    
    if not auth_token:
        log_test("Duplicate brand rejection", False, "No auth token available")
        return
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/brands",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={"name": "My Custom Brand"},
            timeout=10
        )
        
        if response.status_code == 400:
            if "existe déjà" in response.text or "already" in response.text.lower():
                log_test("Duplicate brand rejection", True, "Correctly rejected duplicate brand")
            else:
                log_test("Duplicate brand rejection", False, f"Wrong error message: {response.text}")
        else:
            log_test("Duplicate brand rejection", False, f"Should return 400, got {response.status_code}")
    
    except Exception as e:
        log_test("Duplicate brand rejection", False, f"Exception: {str(e)}")


# ==================== TEST 6: ADD CLOTHING ITEM ====================
def test_add_clothing():
    """Test adding a clothing item with photo"""
    global clothing_item_id
    
    print("\n" + "="*60)
    print("TEST 6: Add Clothing Item")
    print("="*60)
    
    if not auth_token:
        log_test("Add clothing item", False, "No auth token available")
        return
    
    if not custom_brand_id:
        log_test("Add clothing item", False, "No custom brand ID available")
        return
    
    try:
        photo_base64 = create_sample_image_base64()
        
        response = requests.post(
            f"{BACKEND_URL}/clothes",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Test T-Shirt",
                "brand_id": custom_brand_id,
                "style": "Casual",
                "rating": 8,
                "photo_base64": photo_base64
            },
            timeout=10
        )
        
        if response.status_code == 200:
            clothing = response.json()
            if "id" in clothing and "name" in clothing:
                clothing_item_id = clothing["id"]
                log_test("Add clothing item", True, f"Clothing ID: {clothing_item_id}, Name: {clothing['name']}")
            else:
                log_test("Add clothing item", False, "Missing id or name in response")
        else:
            log_test("Add clothing item", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Add clothing item", False, f"Exception: {str(e)}")


# ==================== TEST 7: GET ALL CLOTHES ====================
def test_get_clothes():
    """Test getting all clothes"""
    
    print("\n" + "="*60)
    print("TEST 7: Get All Clothes")
    print("="*60)
    
    if not auth_token:
        log_test("Get all clothes", False, "No auth token available")
        return
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/clothes",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            clothes = response.json()
            if isinstance(clothes, list):
                log_test("Get all clothes", True, f"Found {len(clothes)} clothing items")
            else:
                log_test("Get all clothes", False, "Response is not a list")
        else:
            log_test("Get all clothes", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Get all clothes", False, f"Exception: {str(e)}")


# ==================== TEST 8: UPDATE CLOTHING ITEM ====================
def test_update_clothing():
    """Test updating a clothing item"""
    
    print("\n" + "="*60)
    print("TEST 8: Update Clothing Item")
    print("="*60)
    
    if not auth_token:
        log_test("Update clothing item", False, "No auth token available")
        return
    
    if not clothing_item_id:
        log_test("Update clothing item", False, "No clothing item ID available")
        return
    
    try:
        response = requests.put(
            f"{BACKEND_URL}/clothes/{clothing_item_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "rating": 9,
                "style": "Chic"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            clothing = response.json()
            if clothing.get("rating") == 9 and clothing.get("style") == "Chic":
                log_test("Update clothing item", True, f"Updated rating to 9 and style to Chic")
            else:
                log_test("Update clothing item", False, f"Update didn't apply correctly: {clothing}")
        else:
            log_test("Update clothing item", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Update clothing item", False, f"Exception: {str(e)}")


# ==================== TEST 9: CREATE OUTFIT ====================
def test_create_outfit():
    """Test creating an outfit with clothing items"""
    global outfit_id
    
    print("\n" + "="*60)
    print("TEST 9: Create Outfit")
    print("="*60)
    
    if not auth_token:
        log_test("Create outfit", False, "No auth token available")
        return
    
    if not clothing_item_id:
        log_test("Create outfit", False, "No clothing item ID available")
        return
    
    try:
        response = requests.post(
            f"{BACKEND_URL}/outfits",
            headers={"Authorization": f"Bearer {auth_token}"},
            json={
                "name": "Test Outfit",
                "clothes_ids": [clothing_item_id],
                "rating": 7,
                "style": "Casual"
            },
            timeout=10
        )
        
        if response.status_code == 200:
            outfit = response.json()
            if "id" in outfit and "name" in outfit:
                outfit_id = outfit["id"]
                log_test("Create outfit", True, f"Outfit ID: {outfit_id}, Name: {outfit['name']}")
            else:
                log_test("Create outfit", False, "Missing id or name in response")
        else:
            log_test("Create outfit", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Create outfit", False, f"Exception: {str(e)}")


# ==================== TEST 10: GET ALL OUTFITS ====================
def test_get_outfits():
    """Test getting all outfits"""
    
    print("\n" + "="*60)
    print("TEST 10: Get All Outfits")
    print("="*60)
    
    if not auth_token:
        log_test("Get all outfits", False, "No auth token available")
        return
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/outfits",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            outfits = response.json()
            if isinstance(outfits, list):
                log_test("Get all outfits", True, f"Found {len(outfits)} outfits")
            else:
                log_test("Get all outfits", False, "Response is not a list")
        else:
            log_test("Get all outfits", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Get all outfits", False, f"Exception: {str(e)}")


# ==================== TEST 11: GET BRAND STATISTICS ====================
def test_get_brand_stats():
    """Test getting brand statistics"""
    
    print("\n" + "="*60)
    print("TEST 11: Get Brand Statistics")
    print("="*60)
    
    if not auth_token:
        log_test("Get brand statistics", False, "No auth token available")
        return
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/stats/brands",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            stats = response.json()
            if isinstance(stats, list):
                log_test("Get brand statistics", True, f"Found statistics for {len(stats)} brands")
            else:
                log_test("Get brand statistics", False, "Response is not a list")
        else:
            log_test("Get brand statistics", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Get brand statistics", False, f"Exception: {str(e)}")


# ==================== TEST 12: GET STYLE STATISTICS ====================
def test_get_style_stats():
    """Test getting style statistics"""
    
    print("\n" + "="*60)
    print("TEST 12: Get Style Statistics")
    print("="*60)
    
    if not auth_token:
        log_test("Get style statistics", False, "No auth token available")
        return
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/stats/styles",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            stats = response.json()
            if isinstance(stats, list):
                log_test("Get style statistics", True, f"Found statistics for {len(stats)} styles")
            else:
                log_test("Get style statistics", False, "Response is not a list")
        else:
            log_test("Get style statistics", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Get style statistics", False, f"Exception: {str(e)}")


# ==================== TEST 13: INVALID AUTH TOKEN ====================
def test_invalid_auth():
    """Test with invalid auth token"""
    
    print("\n" + "="*60)
    print("TEST 13: Invalid Auth Token")
    print("="*60)
    
    try:
        response = requests.get(
            f"{BACKEND_URL}/brands",
            headers={"Authorization": "Bearer invalid_token_12345"},
            timeout=10
        )
        
        if response.status_code == 401:
            log_test("Invalid auth rejection", True, "Correctly rejected invalid token")
        else:
            log_test("Invalid auth rejection", False, f"Should return 401, got {response.status_code}")
    
    except Exception as e:
        log_test("Invalid auth rejection", False, f"Exception: {str(e)}")


# ==================== TEST 14: DELETE CLOTHING ITEM ====================
def test_delete_clothing():
    """Test deleting a clothing item"""
    
    print("\n" + "="*60)
    print("TEST 14: Delete Clothing Item")
    print("="*60)
    
    if not auth_token:
        log_test("Delete clothing item", False, "No auth token available")
        return
    
    if not clothing_item_id:
        log_test("Delete clothing item", False, "No clothing item ID available")
        return
    
    try:
        response = requests.delete(
            f"{BACKEND_URL}/clothes/{clothing_item_id}",
            headers={"Authorization": f"Bearer {auth_token}"},
            timeout=10
        )
        
        if response.status_code == 200:
            log_test("Delete clothing item", True, "Successfully deleted clothing item")
        else:
            log_test("Delete clothing item", False, f"Status {response.status_code}: {response.text}")
    
    except Exception as e:
        log_test("Delete clothing item", False, f"Exception: {str(e)}")


# ==================== MAIN TEST RUNNER ====================
def run_all_tests():
    """Run all backend tests"""
    print("\n" + "="*80)
    print("BACKEND API TESTING - STYLE EVALUATOR APP")
    print("="*80)
    print(f"Backend URL: {BACKEND_URL}")
    print(f"Test User: {TEST_EMAIL}")
    print("="*80)
    
    # Run tests in sequence
    test_register()
    
    # If registration failed, try login
    if not auth_token:
        test_login()
    
    # Only continue if we have auth token
    if auth_token:
        test_get_brands()
        test_add_custom_brand()
        test_add_duplicate_brand()
        test_add_clothing()
        test_get_clothes()
        test_update_clothing()
        test_create_outfit()
        test_get_outfits()
        test_get_brand_stats()
        test_get_style_stats()
        test_invalid_auth()
        test_delete_clothing()
    else:
        print("\n❌ Cannot continue tests without authentication")
    
    # Print summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"✅ Passed: {test_results['passed']}")
    print(f"❌ Failed: {test_results['failed']}")
    print(f"Total: {test_results['passed'] + test_results['failed']}")
    
    if test_results['errors']:
        print("\n" + "="*80)
        print("FAILED TESTS:")
        print("="*80)
        for error in test_results['errors']:
            print(f"❌ {error}")
    
    print("\n" + "="*80)
    
    return test_results['failed'] == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
