from typing import List, Optional

import json
import os

from ..schemas.recommendations import (
    AIChosenPlant,
    AIRecommendationRequest,
    AIRecommendationResponse,
    MaintenanceLevel,
    PlantRecommendation,
    PlantScoreBreakdown,
    RecommendationRequest,
)


# Temporary in-memory plant dataset.
# Later this can be replaced by PostgreSQL-backed models.
PLANTS = [
    {
        "id": 1,
        "name_tr": "Lavanta",
        "name_latin": "Lavandula angustifolia",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "sandy", "loam"],
        "water_need": "low",
        "maintenance_level": "low",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean"],
        "cost_level": "medium",
        "maintenance_summary": "Düşük bakım, güneş seven aromatik çalı. Kuraklığa dayanıklı.",
    },
    {
        "id": 2,
        "name_tr": "Gül",
        "name_latin": "Rosa spp.",
        "sun_requirement": "full_sun",
        "soil_types": ["loam", "well_drained", "organic"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "high",
        "maintenance_summary": "Düzenli budama, gübreleme ve sulama isteyen çalı.",
    },
    {
        "id": 3,
        "name_tr": "Biberiye",
        "name_latin": "Rosmarinus officinalis",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "sandy"],
        "water_need": "low",
        "maintenance_level": "low",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean"],
        "cost_level": "low",
        "maintenance_summary": "Akdeniz iklimine uygun, aromatik, kuraklığa dayanıklı çalı.",
    },
    {
        "id": 4,
        "name_tr": "Zakkum",
        "name_latin": "Nerium oleander",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "loam"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean"],
        "cost_level": "medium",
        "maintenance_summary": "Yol kenarları için uygun, tuza ve rüzgâra dayanıklı çalı.",
    },
    {
        "id": 5,
        "name_tr": "Yasemin",
        "name_latin": "Jasminum officinale",
        "sun_requirement": "partial_shade",
        "soil_types": ["loam", "organic", "well_drained"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Hoş kokulu tırmanıcı, yarı gölgede iyi gelişir.",
    },
    {
        "id": 6,
        "name_tr": "Ortanca",
        "name_latin": "Hydrangea macrophylla",
        "sun_requirement": "partial_shade",
        "soil_types": ["loam", "organic"],
        "water_need": "high",
        "maintenance_level": "medium",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Nemli, organik maddece zengin toprak seven çalı.",
    },
    {
        "id": 7,
        "name_tr": "Leylandi",
        "name_latin": "× Cupressocyparis leylandii",
        "sun_requirement": "full_sun",
        "soil_types": ["loam", "clay", "well_drained"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Hızlı büyüyen, çit ve perdeleme amaçlı kullanılan iğne yapraklı.",
    },
    {
        "id": 8,
        "name_tr": "Akçaağaç",
        "name_latin": "Acer platanoides",
        "sun_requirement": "partial_shade",
        "soil_types": ["loam", "clay"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "exposed",
        "climate_zones": ["Temperate"],
        "cost_level": "high",
        "maintenance_summary": "Geniş gölgeli taç yapan yaprak döken ağaç.",
    },
    {
        "id": 9,
        "name_tr": "Doğu Çınarı",
        "name_latin": "Platanus orientalis",
        "sun_requirement": "full_sun",
        "soil_types": ["loam", "clay"],
        "water_need": "high",
        "maintenance_level": "medium",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "high",
        "maintenance_summary": "Park ve bulvarlarda gölgelik amacıyla kullanılan büyük ağaç.",
    },
    {
        "id": 10,
        "name_tr": "Manolya",
        "name_latin": "Magnolia grandiflora",
        "sun_requirement": "full_sun",
        "soil_types": ["loam", "organic", "well_drained"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "high",
        "maintenance_summary": "Büyük, kokulu çiçekli, herdem yeşil gösterişli ağaç.",
    },
    {
        "id": 11,
        "name_tr": "Mazı",
        "name_latin": "Thuja occidentalis",
        "sun_requirement": "full_sun",
        "soil_types": ["loam", "well_drained"],
        "water_need": "medium",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Formlu çit ve vurgu bitkisi olarak kullanılan iğne yapraklı.",
    },
    {
        "id": 12,
        "name_tr": "Sardunya",
        "name_latin": "Pelargonium x hortorum",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "loam"],
        "water_need": "medium",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean"],
        "cost_level": "low",
        "maintenance_summary": "Saksı ve bordürlerde kullanılan çiçekli mevsimlik.",
    },
    {
        "id": 13,
        "name_tr": "Begonya",
        "name_latin": "Begonia semperflorens",
        "sun_requirement": "shade",
        "soil_types": ["loam", "organic"],
        "water_need": "medium",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "low",
        "maintenance_summary": "Gölgede çiçeklenen, renkli yapraklı ve çiçekli yer örtücü.",
    },
    {
        "id": 14,
        "name_tr": "Fesleğen",
        "name_latin": "Ocimum basilicum",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "loam"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean"],
        "cost_level": "low",
        "maintenance_summary": "Aromatik mutfak bitkisi, saksı ve küçük alanlar için uygun.",
    },
    {
        "id": 15,
        "name_tr": "Oya Ağacı",
        "name_latin": "Lagerstroemia indica",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "loam"],
        "water_need": "medium",
        "maintenance_level": "medium",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Yaz çiçeklenmesi güçlü, küçük ağaç formunda süs bitkisi.",
    },
    {
        "id": 16,
        "name_tr": "Zeytin",
        "name_latin": "Olea europaea",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "sandy", "loam"],
        "water_need": "low",
        "maintenance_level": "low",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean"],
        "cost_level": "high",
        "maintenance_summary": "Akdeniz iklimine özgü, kuraklığa ve tuza dayanıklı ağaç.",
    },
    {
        "id": 17,
        "name_tr": "Defne",
        "name_latin": "Laurus nobilis",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "loam"],
        "water_need": "medium",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean"],
        "cost_level": "medium",
        "maintenance_summary": "Aromatik yapraklı, budamaya uygun, çit veya vurgu olarak kullanılabilen çalı/ağaççık.",
    },
    {
        "id": 18,
        "name_tr": "Yer Örtücü Sardunya",
        "name_latin": "Geranium macrorrhizum",
        "sun_requirement": "partial_shade",
        "soil_types": ["loam", "well_drained"],
        "water_need": "low",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Temperate"],
        "cost_level": "medium",
        "maintenance_summary": "Erozyon kontrolü ve gölgeli alanlarda yer örtücü olarak kullanılır.",
    },
    {
        "id": 19,
        "name_tr": "Sarmaşık",
        "name_latin": "Hedera helix",
        "sun_requirement": "shade",
        "soil_types": ["loam", "organic"],
        "water_need": "medium",
        "maintenance_level": "low",
        "wind_tolerance": "sheltered",
        "climate_zones": ["Mediterranean", "Temperate"],
        "cost_level": "low",
        "maintenance_summary": "Gölgede duvar, ağaç gövdesi ve zemin örtüsü için kullanılan tırmanıcı.",
    },
    {
        "id": 20,
        "name_tr": "Lavanta 'Hidcote'",
        "name_latin": "Lavandula angustifolia 'Hidcote'",
        "sun_requirement": "full_sun",
        "soil_types": ["well_drained", "sandy"],
        "water_need": "low",
        "maintenance_level": "low",
        "wind_tolerance": "exposed",
        "climate_zones": ["Mediterranean"],
        "cost_level": "medium",
        "maintenance_summary": "Kompakt formda, mor çiçekli, bordür ve saksılar için uygun lavanta kültivarı.",
    },
]


def classify_score(total_score: int) -> str:
    if total_score >= 8:
        return "Çok Uygun"
    if total_score >= 3:
        return "Uygun"
    return "Önerilmez"


def map_city_to_climate(city: str, country: str) -> str:
    """Map city to climate zone with expanded Turkish city coverage."""
    normalized_city = city.lower().strip()
    normalized_country = country.lower().strip()

    # Turkey-specific mappings
    if normalized_country in {"türkiye", "turkey", "tr"}:
        # Mediterranean coast cities
        mediterranean_cities = {
            "izmir", "antalya", "mersin", "adana", "hatay", "muğla",
            "aydın", "denizli", "isparta", "burdur", "fethiye", "bodrum",
            "marmaris", "kuşadası", "çeşme", "alanya", "side", "kemer",
            "kaş", "kalkan", "ölüdeniz"
        }
        # Continental/Temperate cities (inland, central, northern)
        temperate_cities = {
            "istanbul", "ankara", "bursa", "eskişehir", "konya", "kayseri",
            "sivas", "erzurum", "trabzon", "samsun", "ordu", "giresun",
            "rize", "artvin", "kütahya", "afyon", "çankırı", "çorum",
            "kastamonu", "sinop", "amasya", "tokat", "yozgat", "kırıkkale",
            "aksaray", "niğde", "nevşehir", "kırşehir", "düzce", "bolu",
            "sakarya", "kocaeli", "edirne", "kırklareli", "tekirdağ",
            "çanakkale", "balıkesir", "manisa", "uşak"
        }

        if normalized_city in mediterranean_cities:
            return "Mediterranean"
        if normalized_city in temperate_cities:
            return "Temperate"

        # Fallback: if ends with common Turkish suffixes, try regional heuristic
        # Aegean/Mediterranean coast indicators
        if any(x in normalized_city for x in ["deniz", "sahil", "kıyı", "plaj"]):
            return "Mediterranean"

    # Generic global mappings (for non-Turkey locations)
    # Mediterranean countries
    if normalized_country in {
        "greece", "yunanistan", "italy", "italya", "spain", "ispanya",
        "portugal", "portekiz", "croatia", "hırvatistan", "greece",
        "morocco", "fas", "tunisia", "tunus", "israel", "israil"
    }:
        return "Mediterranean"

    # Temperate countries
    if normalized_country in {
        "france", "fransa", "germany", "almanya", "uk", "england",
        "ingiltere", "netherlands", "hollanda", "belgium", "belçika",
        "austria", "avusturya", "poland", "polonya", "czech", "çek",
        "usa", "abd", "canada", "kanada"
    }:
        return "Temperate"

    # If we still don't know, return Unknown
    return "Unknown"


async def get_recommendations(
    payload: RecommendationRequest,
) -> List[PlantRecommendation]:
    climate_zone = map_city_to_climate(payload.city, payload.country)

    recommendations: List[PlantRecommendation] = []

    for plant in PLANTS:
        breakdown = PlantScoreBreakdown(
            sun=0,
            soil=0,
            water=0,
            maintenance=0,
            wind=0,
            climate=0,
        )

        # Sun requirement
        if plant["sun_requirement"] == payload.sun_exposure.value:
            breakdown.sun = 3
        elif (
            plant["sun_requirement"] == "partial_shade"
            and payload.sun_exposure.value in {"full_sun", "shade"}
        ):
            breakdown.sun = 1
        else:
            breakdown.sun = -3

        # Soil compatibility
        if payload.soil_type.value in plant["soil_types"]:
            breakdown.soil = 3
        else:
            breakdown.soil = -2

        # Water need
        water_need = plant["water_need"]
        if water_need == payload.watering_preference.value:
            breakdown.water = 2
        elif {water_need, payload.watering_preference.value} in [
            {"low", "medium"},
            {"medium", "high"},
        ]:
            breakdown.water = 1
        else:
            breakdown.water = -2

        # Maintenance
        plant_level = MaintenanceLevel(plant["maintenance_level"])
        user_level = payload.maintenance_preference
        if plant_level == user_level:
            breakdown.maintenance = 2
        elif plant_level == MaintenanceLevel.low and user_level in {
            MaintenanceLevel.medium,
            MaintenanceLevel.high,
        }:
            breakdown.maintenance = 2
        elif plant_level == MaintenanceLevel.medium and user_level == MaintenanceLevel.high:
            breakdown.maintenance = 1
        else:
            breakdown.maintenance = -2

        # Wind
        user_wind = payload.wind_exposure.value
        plant_wind = plant["wind_tolerance"]
        if user_wind == "exposed" and plant_wind in {"exposed", "both"}:
            breakdown.wind = 1
        elif user_wind == "sheltered" and plant_wind in {"sheltered", "both"}:
            breakdown.wind = 1
        else:
            breakdown.wind = -1

        # Climate
        if climate_zone != "Unknown" and climate_zone in plant["climate_zones"]:
            breakdown.climate = 3
        elif climate_zone == "Unknown":
            breakdown.climate = 0
        else:
            breakdown.climate = -3

        total_score = (
            breakdown.sun
            + breakdown.soil
            + breakdown.water
            + breakdown.maintenance
            + breakdown.wind
            + breakdown.climate
        )

        suitability_status = classify_score(total_score)

        recommendations.append(
            PlantRecommendation(
                plant_id=plant["id"],
                name_tr=plant["name_tr"],
                name_latin=plant["name_latin"],
                suitability_status=suitability_status,
                total_score=total_score,
                cost_level=plant["cost_level"],
                maintenance_summary=plant["maintenance_summary"],
                breakdown=breakdown,
            )
        )

    # Sort by score descending and return TOP 5 only
    recommendations.sort(key=lambda p: p.total_score, reverse=True)
    return recommendations[:5]


async def get_ai_recommendation(
    payload: AIRecommendationRequest,
) -> AIRecommendationResponse:
    rule_based = await get_recommendations(payload)
    top_n = max(1, min(payload.top_n, len(rule_based)))
    top_candidates = rule_based[:top_n]

    if not top_candidates:
        return AIRecommendationResponse(rule_based_results=rule_based, ai_best=None)

    plants_payload = [
        {
            "plant_id": p.plant_id,
            "name_tr": p.name_tr,
            "name_latin": p.name_latin,
            "total_score": p.total_score,
            "suitability_status": p.suitability_status,
            "breakdown": p.breakdown.model_dump(),
        }
        for p in top_candidates
    ]

    site_conditions = {
        "city": payload.city,
        "country": payload.country,
        "sun_exposure": payload.sun_exposure.value,
        "soil_type": payload.soil_type.value,
        "watering_preference": payload.watering_preference.value,
        "maintenance_preference": payload.maintenance_preference.value,
        "wind_exposure": payload.wind_exposure.value,
    }

    system_message = (
        "Sen bir peyzaj mimarı ve bahçe tasarım uzmanısın. "
        "Kullanıcının verdiği alan koşullarına (şehir, iklim, güneş durumu, toprak, sulama ve bakım tercihleri) göre "
        "en uygun bitkiyi seç ve neden o koşullara ideal olduğunu detaylıca açıkla. "
        "Açıklamanda şehrin iklim özelliklerini, kullanıcının tercihlerini ve bitkinin bu koşullara uyumunu vurgula. "
        "Türkçe yanıt ver."
    )

    # Get climate zone for better context
    climate_zone = map_city_to_climate(payload.city, payload.country)

    # Sort plants_payload by total_score to make it clear which is highest
    plants_payload_sorted = sorted(plants_payload, key=lambda x: x["total_score"], reverse=True)
    highest_score = plants_payload_sorted[0]["total_score"]
    highest_plant_id = plants_payload_sorted[0]["plant_id"]
    highest_plant_name = plants_payload_sorted[0]["name_tr"]

    # Create detailed site analysis
    site_analysis = (
        f"📍 Konum: {payload.city}, {payload.country} (İklim Bölgesi: {climate_zone})\n"
        f"☀️ Güneş Durumu: {payload.sun_exposure.value}\n"
        f"🌱 Toprak Türü: {payload.soil_type.value}\n"
        f"💧 Sulama Tercihi: {payload.watering_preference.value}\n"
        f"🔧 Bakım Tercihi: {payload.maintenance_preference.value}\n"
        f"💨 Rüzgar Durumu: {payload.wind_exposure.value}"
    )

    user_message = (
        f"KULLANICININ ALAN KOŞULLARI VE TERCİHLERİ:\n{site_analysis}\n\n"
        f"KURAL TABANLI MOTOR SONUÇLARI:\n"
        f"Sistemimiz {payload.city} için {len(plants_payload_sorted)} bitki analiz etti ve skorlarına göre sıraladı:\n"
        f"{json.dumps(plants_payload_sorted, ensure_ascii=False, indent=2)}\n\n"
        f"ÖNEMLİ TALİMAT:\n"
        f"En yüksek skora sahip bitki: '{highest_plant_name}' (ID: {highest_plant_id}, Skor: {highest_score})\n"
        f"MUTLAKA bu en yüksek skorlu bitkiyi seç.\n\n"
        f"AÇIKLAMANDAKİ ZORUNLU KONULAR:\n"
        f"1. {payload.city}'nın iklim özellikleri ({climate_zone}) ve seçilen bitkinin bu iklime uygunluğu\n"
        f"2. Kullanıcının güneş durumu ({payload.sun_exposure.value}) tercihine uygunluğu\n"
        f"3. Toprak türü ({payload.soil_type.value}) ile uyumu\n"
        f"4. Sulama ({payload.watering_preference.value}) ve bakım ({payload.maintenance_preference.value}) tercihlerine uygunluğu\n"
        f"5. Skorunun neden bu kadar yüksek olduğu (breakdown detaylarına bak)\n\n"
        "Cevabını SADECE şu JSON formatında ver (başka açıklama ekleme): "
        '{"plant_id": sayı, "reasoning": "detaylı açıklama (Türkçe, minimum 100 karakter)"}'
    )

    try:
        import httpx

        openrouter_key = os.getenv("OPENROUTER_API_KEY")
        if not openrouter_key:
            return AIRecommendationResponse(rule_based_results=rule_based, ai_best=None)

        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {openrouter_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "meta-llama/llama-3.2-3b-instruct:free",
                    "messages": [
                        {"role": "system", "content": system_message},
                        {"role": "user", "content": user_message},
                    ],
                    "temperature": 0.3,
                },
                timeout=30.0,
            )
            response.raise_for_status()
            data = response.json()
            print("\n🤖 OpenRouter raw response:", json.dumps(data, indent=2, ensure_ascii=False))

        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        print("\n📝 AI content:", content)
        
        if not content:
            print("⚠️ AI yanıt boş!")
            return AIRecommendationResponse(rule_based_results=rule_based, ai_best=None)

        # Parse JSON from AI response
        parsed = json.loads(content)
        print("\n✅ Parsed AI response:", parsed)
        
        plant_id = int(parsed.get("plant_id"))
        reasoning = str(parsed.get("reasoning", ""))
        
        print(f"\n⭐ AI selected plant_id: {plant_id}")
        print(f"💬 AI reasoning: {reasoning}")

        # Find the matching plant in rule-based results
        chosen = next((p for p in rule_based if p.plant_id == plant_id), None)
        if not chosen:
            # If the AI returned an id we don't have, fall back to top candidate
            chosen = top_candidates[0]
            reasoning = "AI yanıtı beklenmeyen bir bitki seçti; en yüksek skorlu bitki gösteriliyor."

        ai_choice = AIChosenPlant(plant_id=chosen.plant_id, reasoning=reasoning)

        return AIRecommendationResponse(
            rule_based_results=rule_based,
            ai_best=ai_choice,
        )
    except Exception:
        # On any error, gracefully degrade to rule-based only
        return AIRecommendationResponse(rule_based_results=rule_based, ai_best=None)
