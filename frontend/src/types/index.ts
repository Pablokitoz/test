export interface Brand {
  id: string;
  name: string;
  normalized_name: string;
  status: string;
  created_at: string;
}

export interface Clothes {
  id: string;
  user_id: string;
  name: string;
  brand_id: string;
  brand_name: string;
  style: string;
  rating: number;
  photo_base64: string;
  created_at: string;
}

export interface Outfit {
  id: string;
  user_id: string;
  name: string;
  clothes_ids: string[];
  clothes: Clothes[];
  rating: number;
  style: string;
  created_at: string;
}

export interface BrandStats {
  brand_name: string;
  count: number;
  average_rating: number;
}

export interface StyleStats {
  style: string;
  clothes_count: number;
  outfits_count: number;
  average_clothes_rating: number;
  average_outfits_rating: number;
}