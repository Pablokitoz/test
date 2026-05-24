from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from bson import ObjectId
import os
import logging
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Create the main app
app = FastAPI(title="Style Evaluation API")
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== MODELS ====================

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")


# User Models
class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


# Brand Models
class BrandCreate(BaseModel):
    name: str

class BrandResponse(BaseModel):
    id: str
    name: str
    normalized_name: str
    status: str  # "approved" or "pending"
    created_at: datetime


# Clothes Models
class ClothesCreate(BaseModel):
    name: str
    brand_id: str
    style: str  # Casual, Formel, Sportif, Streetwear, Chic, Décontracté
    rating: int  # 1-10
    photo_base64: str

class ClothesUpdate(BaseModel):
    name: Optional[str] = None
    brand_id: Optional[str] = None
    style: Optional[str] = None
    rating: Optional[int] = None
    photo_base64: Optional[str] = None

class ClothesResponse(BaseModel):
    id: str
    user_id: str
    name: str
    brand_id: str
    brand_name: str
    style: str
    rating: int
    photo_base64: str
    created_at: datetime


# Outfit Models
class OutfitCreate(BaseModel):
    name: str
    clothes_ids: List[str]
    rating: int  # 1-10
    style: str

class OutfitUpdate(BaseModel):
    name: Optional[str] = None
    clothes_ids: Optional[List[str]] = None
    rating: Optional[int] = None
    style: Optional[str] = None

class OutfitResponse(BaseModel):
    id: str
    user_id: str
    name: str
    clothes_ids: List[str]
    clothes: List[ClothesResponse]
    rating: int
    style: str
    created_at: datetime


# Stats Models
class BrandStats(BaseModel):
    brand_name: str
    count: int
    average_rating: float

class StyleStats(BaseModel):
    style: str
    clothes_count: int
    outfits_count: int
    average_clothes_rating: float
    average_outfits_rating: float


# ==================== HELPERS ====================

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def normalize_brand_name(name: str) -> str:
    """Normalize brand name for duplicate checking"""
    return name.lower().strip()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        
        user = await db.users.find_one({"_id": ObjectId(user_id)})
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/register", response_model=TokenResponse)
async def register(user_data: UserRegister):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user_dict = {
        "email": user_data.email,
        "password": hash_password(user_data.password),
        "name": user_data.name,
        "created_at": datetime.utcnow()
    }
    
    result = await db.users.insert_one(user_dict)
    user_id = str(result.inserted_id)
    
    # Create token
    access_token = create_access_token(data={"sub": user_id})
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user_id,
            email=user_data.email,
            name=user_data.name
        )
    )


@api_router.post("/auth/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    # Find user
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Create token
    user_id = str(user["_id"])
    access_token = create_access_token(data={"sub": user_id})
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user_id,
            email=user["email"],
            name=user["name"]
        )
    )


# ==================== BRANDS ROUTES ====================

@api_router.get("/brands", response_model=List[BrandResponse])
async def get_brands(current_user: dict = Depends(get_current_user)):
    """Get all approved brands"""
    brands = await db.brands.find({"status": "approved"}).sort("name", 1).to_list(1000)
    
    return [
        BrandResponse(
            id=str(brand["_id"]),
            name=brand["name"],
            normalized_name=brand["normalized_name"],
            status=brand["status"],
            created_at=brand["created_at"]
        )
        for brand in brands
    ]


@api_router.post("/brands", response_model=BrandResponse)
async def create_brand(brand_data: BrandCreate, current_user: dict = Depends(get_current_user)):
    """Create a new brand with duplicate validation"""
    normalized = normalize_brand_name(brand_data.name)
    
    # Check for duplicates
    existing = await db.brands.find_one({"normalized_name": normalized})
    if existing:
        raise HTTPException(status_code=400, detail="Cette marque existe déjà")
    
    # Create brand (auto-approved for MVP, can add approval workflow later)
    brand_dict = {
        "name": brand_data.name.strip(),
        "normalized_name": normalized,
        "status": "approved",  # Auto-approve for MVP
        "created_by": str(current_user["_id"]),
        "created_at": datetime.utcnow()
    }
    
    result = await db.brands.insert_one(brand_dict)
    brand_dict["_id"] = result.inserted_id
    
    return BrandResponse(
        id=str(brand_dict["_id"]),
        name=brand_dict["name"],
        normalized_name=brand_dict["normalized_name"],
        status=brand_dict["status"],
        created_at=brand_dict["created_at"]
    )


# ==================== CLOTHES ROUTES ====================

@api_router.get("/clothes", response_model=List[ClothesResponse])
async def get_clothes(current_user: dict = Depends(get_current_user)):
    """Get all clothes for current user"""
    user_id = str(current_user["_id"])
    clothes_list = await db.clothes.find({"user_id": user_id}).sort("created_at", -1).to_list(1000)
    
    result = []
    for cloth in clothes_list:
        # Get brand name
        brand = await db.brands.find_one({"_id": ObjectId(cloth["brand_id"])})
        brand_name = brand["name"] if brand else "Unknown"
        
        result.append(ClothesResponse(
            id=str(cloth["_id"]),
            user_id=cloth["user_id"],
            name=cloth["name"],
            brand_id=cloth["brand_id"],
            brand_name=brand_name,
            style=cloth["style"],
            rating=cloth["rating"],
            photo_base64=cloth["photo_base64"],
            created_at=cloth["created_at"]
        ))
    
    return result


@api_router.post("/clothes", response_model=ClothesResponse)
async def create_clothes(clothes_data: ClothesCreate, current_user: dict = Depends(get_current_user)):
    """Create new clothing item"""
    # Validate rating
    if not 1 <= clothes_data.rating <= 10:
        raise HTTPException(status_code=400, detail="La note doit être entre 1 et 10")
    
    # Validate brand exists
    brand = await db.brands.find_one({"_id": ObjectId(clothes_data.brand_id)})
    if not brand:
        raise HTTPException(status_code=404, detail="Marque non trouvée")
    
    # Create clothes
    clothes_dict = {
        "user_id": str(current_user["_id"]),
        "name": clothes_data.name,
        "brand_id": clothes_data.brand_id,
        "style": clothes_data.style,
        "rating": clothes_data.rating,
        "photo_base64": clothes_data.photo_base64,
        "created_at": datetime.utcnow()
    }
    
    result = await db.clothes.insert_one(clothes_dict)
    clothes_dict["_id"] = result.inserted_id
    
    return ClothesResponse(
        id=str(clothes_dict["_id"]),
        user_id=clothes_dict["user_id"],
        name=clothes_dict["name"],
        brand_id=clothes_dict["brand_id"],
        brand_name=brand["name"],
        style=clothes_dict["style"],
        rating=clothes_dict["rating"],
        photo_base64=clothes_dict["photo_base64"],
        created_at=clothes_dict["created_at"]
    )


@api_router.get("/clothes/{clothes_id}", response_model=ClothesResponse)
async def get_clothes_by_id(clothes_id: str, current_user: dict = Depends(get_current_user)):
    """Get specific clothing item"""
    cloth = await db.clothes.find_one({"_id": ObjectId(clothes_id), "user_id": str(current_user["_id"])})
    if not cloth:
        raise HTTPException(status_code=404, detail="Vêtement non trouvé")
    
    brand = await db.brands.find_one({"_id": ObjectId(cloth["brand_id"])})
    brand_name = brand["name"] if brand else "Unknown"
    
    return ClothesResponse(
        id=str(cloth["_id"]),
        user_id=cloth["user_id"],
        name=cloth["name"],
        brand_id=cloth["brand_id"],
        brand_name=brand_name,
        style=cloth["style"],
        rating=cloth["rating"],
        photo_base64=cloth["photo_base64"],
        created_at=cloth["created_at"]
    )


@api_router.put("/clothes/{clothes_id}", response_model=ClothesResponse)
async def update_clothes(clothes_id: str, clothes_data: ClothesUpdate, current_user: dict = Depends(get_current_user)):
    """Update clothing item"""
    cloth = await db.clothes.find_one({"_id": ObjectId(clothes_id), "user_id": str(current_user["_id"])})
    if not cloth:
        raise HTTPException(status_code=404, detail="Vêtement non trouvé")
    
    # Build update dict
    update_dict = {}
    if clothes_data.name is not None:
        update_dict["name"] = clothes_data.name
    if clothes_data.brand_id is not None:
        # Validate brand
        brand = await db.brands.find_one({"_id": ObjectId(clothes_data.brand_id)})
        if not brand:
            raise HTTPException(status_code=404, detail="Marque non trouvée")
        update_dict["brand_id"] = clothes_data.brand_id
    if clothes_data.style is not None:
        update_dict["style"] = clothes_data.style
    if clothes_data.rating is not None:
        if not 1 <= clothes_data.rating <= 10:
            raise HTTPException(status_code=400, detail="La note doit être entre 1 et 10")
        update_dict["rating"] = clothes_data.rating
    if clothes_data.photo_base64 is not None:
        update_dict["photo_base64"] = clothes_data.photo_base64
    
    if update_dict:
        await db.clothes.update_one({"_id": ObjectId(clothes_id)}, {"$set": update_dict})
    
    # Get updated cloth
    updated_cloth = await db.clothes.find_one({"_id": ObjectId(clothes_id)})
    brand = await db.brands.find_one({"_id": ObjectId(updated_cloth["brand_id"])})
    
    return ClothesResponse(
        id=str(updated_cloth["_id"]),
        user_id=updated_cloth["user_id"],
        name=updated_cloth["name"],
        brand_id=updated_cloth["brand_id"],
        brand_name=brand["name"] if brand else "Unknown",
        style=updated_cloth["style"],
        rating=updated_cloth["rating"],
        photo_base64=updated_cloth["photo_base64"],
        created_at=updated_cloth["created_at"]
    )


@api_router.delete("/clothes/{clothes_id}")
async def delete_clothes(clothes_id: str, current_user: dict = Depends(get_current_user)):
    """Delete clothing item"""
    result = await db.clothes.delete_one({"_id": ObjectId(clothes_id), "user_id": str(current_user["_id"])})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Vêtement non trouvé")
    
    return {"message": "Vêtement supprimé avec succès"}


# ==================== OUTFITS ROUTES ====================

@api_router.get("/outfits", response_model=List[OutfitResponse])
async def get_outfits(current_user: dict = Depends(get_current_user)):
    """Get all outfits for current user"""
    user_id = str(current_user["_id"])
    outfits = await db.outfits.find({"user_id": user_id}).sort("created_at", -1).to_list(1000)
    
    result = []
    for outfit in outfits:
        # Get clothes details
        clothes_list = []
        for cloth_id in outfit["clothes_ids"]:
            cloth = await db.clothes.find_one({"_id": ObjectId(cloth_id)})
            if cloth:
                brand = await db.brands.find_one({"_id": ObjectId(cloth["brand_id"])})
                clothes_list.append(ClothesResponse(
                    id=str(cloth["_id"]),
                    user_id=cloth["user_id"],
                    name=cloth["name"],
                    brand_id=cloth["brand_id"],
                    brand_name=brand["name"] if brand else "Unknown",
                    style=cloth["style"],
                    rating=cloth["rating"],
                    photo_base64=cloth["photo_base64"],
                    created_at=cloth["created_at"]
                ))
        
        result.append(OutfitResponse(
            id=str(outfit["_id"]),
            user_id=outfit["user_id"],
            name=outfit["name"],
            clothes_ids=outfit["clothes_ids"],
            clothes=clothes_list,
            rating=outfit["rating"],
            style=outfit["style"],
            created_at=outfit["created_at"]
        ))
    
    return result


@api_router.post("/outfits", response_model=OutfitResponse)
async def create_outfit(outfit_data: OutfitCreate, current_user: dict = Depends(get_current_user)):
    """Create new outfit"""
    # Validate rating
    if not 1 <= outfit_data.rating <= 10:
        raise HTTPException(status_code=400, detail="La note doit être entre 1 et 10")
    
    # Validate clothes exist and belong to user
    user_id = str(current_user["_id"])
    clothes_list = []
    for cloth_id in outfit_data.clothes_ids:
        cloth = await db.clothes.find_one({"_id": ObjectId(cloth_id), "user_id": user_id})
        if not cloth:
            raise HTTPException(status_code=404, detail=f"Vêtement {cloth_id} non trouvé")
        clothes_list.append(cloth)
    
    # Create outfit
    outfit_dict = {
        "user_id": user_id,
        "name": outfit_data.name,
        "clothes_ids": outfit_data.clothes_ids,
        "rating": outfit_data.rating,
        "style": outfit_data.style,
        "created_at": datetime.utcnow()
    }
    
    result = await db.outfits.insert_one(outfit_dict)
    outfit_dict["_id"] = result.inserted_id
    
    # Build response with clothes details
    clothes_response = []
    for cloth in clothes_list:
        brand = await db.brands.find_one({"_id": ObjectId(cloth["brand_id"])})
        clothes_response.append(ClothesResponse(
            id=str(cloth["_id"]),
            user_id=cloth["user_id"],
            name=cloth["name"],
            brand_id=cloth["brand_id"],
            brand_name=brand["name"] if brand else "Unknown",
            style=cloth["style"],
            rating=cloth["rating"],
            photo_base64=cloth["photo_base64"],
            created_at=cloth["created_at"]
        ))
    
    return OutfitResponse(
        id=str(outfit_dict["_id"]),
        user_id=outfit_dict["user_id"],
        name=outfit_dict["name"],
        clothes_ids=outfit_dict["clothes_ids"],
        clothes=clothes_response,
        rating=outfit_dict["rating"],
        style=outfit_dict["style"],
        created_at=outfit_dict["created_at"]
    )


@api_router.put("/outfits/{outfit_id}", response_model=OutfitResponse)
async def update_outfit(outfit_id: str, outfit_data: OutfitUpdate, current_user: dict = Depends(get_current_user)):
    """Update outfit"""
    user_id = str(current_user["_id"])
    outfit = await db.outfits.find_one({"_id": ObjectId(outfit_id), "user_id": user_id})
    if not outfit:
        raise HTTPException(status_code=404, detail="Tenue non trouvée")
    
    # Build update dict
    update_dict = {}
    if outfit_data.name is not None:
        update_dict["name"] = outfit_data.name
    if outfit_data.clothes_ids is not None:
        # Validate clothes
        for cloth_id in outfit_data.clothes_ids:
            cloth = await db.clothes.find_one({"_id": ObjectId(cloth_id), "user_id": user_id})
            if not cloth:
                raise HTTPException(status_code=404, detail=f"Vêtement {cloth_id} non trouvé")
        update_dict["clothes_ids"] = outfit_data.clothes_ids
    if outfit_data.rating is not None:
        if not 1 <= outfit_data.rating <= 10:
            raise HTTPException(status_code=400, detail="La note doit être entre 1 et 10")
        update_dict["rating"] = outfit_data.rating
    if outfit_data.style is not None:
        update_dict["style"] = outfit_data.style
    
    if update_dict:
        await db.outfits.update_one({"_id": ObjectId(outfit_id)}, {"$set": update_dict})
    
    # Get updated outfit
    updated_outfit = await db.outfits.find_one({"_id": ObjectId(outfit_id)})
    
    # Get clothes details
    clothes_response = []
    for cloth_id in updated_outfit["clothes_ids"]:
        cloth = await db.clothes.find_one({"_id": ObjectId(cloth_id)})
        if cloth:
            brand = await db.brands.find_one({"_id": ObjectId(cloth["brand_id"])})
            clothes_response.append(ClothesResponse(
                id=str(cloth["_id"]),
                user_id=cloth["user_id"],
                name=cloth["name"],
                brand_id=cloth["brand_id"],
                brand_name=brand["name"] if brand else "Unknown",
                style=cloth["style"],
                rating=cloth["rating"],
                photo_base64=cloth["photo_base64"],
                created_at=cloth["created_at"]
            ))
    
    return OutfitResponse(
        id=str(updated_outfit["_id"]),
        user_id=updated_outfit["user_id"],
        name=updated_outfit["name"],
        clothes_ids=updated_outfit["clothes_ids"],
        clothes=clothes_response,
        rating=updated_outfit["rating"],
        style=updated_outfit["style"],
        created_at=updated_outfit["created_at"]
    )


@api_router.delete("/outfits/{outfit_id}")
async def delete_outfit(outfit_id: str, current_user: dict = Depends(get_current_user)):
    """Delete outfit"""
    result = await db.outfits.delete_one({"_id": ObjectId(outfit_id), "user_id": str(current_user["_id"])})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Tenue non trouvée")
    
    return {"message": "Tenue supprimée avec succès"}


# ==================== STATS ROUTES ====================

@api_router.get("/stats/brands", response_model=List[BrandStats])
async def get_brand_stats(current_user: dict = Depends(get_current_user)):
    """Get statistics by brand"""
    user_id = str(current_user["_id"])
    
    # Aggregate clothes by brand
    pipeline = [
        {"$match": {"user_id": user_id}},
        {"$group": {
            "_id": "$brand_id",
            "count": {"$sum": 1},
            "average_rating": {"$avg": "$rating"}
        }}
    ]
    
    results = await db.clothes.aggregate(pipeline).to_list(1000)
    
    stats = []
    for result in results:
        brand = await db.brands.find_one({"_id": ObjectId(result["_id"])})
        if brand:
            stats.append(BrandStats(
                brand_name=brand["name"],
                count=result["count"],
                average_rating=round(result["average_rating"], 2)
            ))
    
    # Sort by count descending
    stats.sort(key=lambda x: x.count, reverse=True)
    return stats


@api_router.get("/stats/styles", response_model=List[StyleStats])
async def get_style_stats(current_user: dict = Depends(get_current_user)):
    """Get statistics by style"""
    user_id = str(current_user["_id"])
    
    # Get all unique styles from both clothes and outfits
    clothes_list = await db.clothes.find({"user_id": user_id}).to_list(1000)
    outfits_list = await db.outfits.find({"user_id": user_id}).to_list(1000)
    
    styles_dict = {}
    
    # Process clothes
    for cloth in clothes_list:
        style = cloth["style"]
        if style not in styles_dict:
            styles_dict[style] = {
                "clothes_count": 0,
                "outfits_count": 0,
                "clothes_ratings": [],
                "outfits_ratings": []
            }
        styles_dict[style]["clothes_count"] += 1
        styles_dict[style]["clothes_ratings"].append(cloth["rating"])
    
    # Process outfits
    for outfit in outfits_list:
        style = outfit["style"]
        if style not in styles_dict:
            styles_dict[style] = {
                "clothes_count": 0,
                "outfits_count": 0,
                "clothes_ratings": [],
                "outfits_ratings": []
            }
        styles_dict[style]["outfits_count"] += 1
        styles_dict[style]["outfits_ratings"].append(outfit["rating"])
    
    # Build response
    stats = []
    for style, data in styles_dict.items():
        avg_clothes = sum(data["clothes_ratings"]) / len(data["clothes_ratings"]) if data["clothes_ratings"] else 0
        avg_outfits = sum(data["outfits_ratings"]) / len(data["outfits_ratings"]) if data["outfits_ratings"] else 0
        
        stats.append(StyleStats(
            style=style,
            clothes_count=data["clothes_count"],
            outfits_count=data["outfits_count"],
            average_clothes_rating=round(avg_clothes, 2),
            average_outfits_rating=round(avg_outfits, 2)
        ))
    
    # Sort by total items
    stats.sort(key=lambda x: x.clothes_count + x.outfits_count, reverse=True)
    return stats


# ==================== INIT DATA ====================

@app.on_event("startup")
async def startup_event():
    """Initialize default brands"""
    default_brands = [
        "Zara", "H&M", "Nike", "Adidas", "Uniqlo", 
        "Mango", "Pull&Bear", "Bershka", "Massimo Dutti",
        "The North Face", "Levi's", "Calvin Klein", "Tommy Hilfiger",
        "Lacoste", "Ralph Lauren", "Gucci", "Louis Vuitton",
        "Puma", "Reebok", "New Balance", "Vans", "Converse"
    ]
    
    for brand_name in default_brands:
        normalized = normalize_brand_name(brand_name)
        existing = await db.brands.find_one({"normalized_name": normalized})
        if not existing:
            await db.brands.insert_one({
                "name": brand_name,
                "normalized_name": normalized,
                "status": "approved",
                "created_by": "system",
                "created_at": datetime.utcnow()
            })
    
    logger.info("Default brands initialized")


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
