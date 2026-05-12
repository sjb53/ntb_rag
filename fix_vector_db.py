#!/usr/bin/env python3
"""
Script to clean and populate vector database with proper Nepal tourism data
"""
import chromadb
from chromadb.config import Settings
import json
from datetime import datetime

def clean_and_populate_db():
    """Clean bad data and add proper Nepal tourism content"""
    
    print("🔧 Cleaning and populating vector database...")
    
    # Initialize ChromaDB
    client = chromadb.PersistentClient(
        path="./data/chroma_db",
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Get or create collection
    try:
        client.delete_collection("nepal_tourism")
        print("✅ Deleted old collection")
    except:
        pass
    
    collection = client.create_collection(
        name="nepal_tourism",
        metadata={"description": "Nepal tourism knowledge base"}
    )
    
    print("✅ Created fresh collection")
    
    # Comprehensive Nepal tourism data
    nepal_tourism_data = [
        {
            "title": "Everest Base Camp Trek - Complete Guide",
            "content": """Everest Base Camp Trek is one of the most iconic trekking adventures in the world. 
            
Duration: 12-14 days
Difficulty: Challenging
Best Season: Spring (March-May) and Autumn (September-November)
Maximum Altitude: 5,364m (17,598 ft)

Itinerary Overview:
Day 1: Fly Kathmandu to Lukla (2,860m), trek to Phakding (2,610m)
Day 2: Trek to Namche Bazaar (3,440m) - 6-7 hours
Day 3: Acclimatization day in Namche Bazaar
Day 4: Trek to Tengboche (3,860m) - 5-6 hours
Day 5: Trek to Dingboche (4,410m) - 5-6 hours
Day 6: Acclimatization day in Dingboche
Day 7: Trek to Lobuche (4,910m) - 5-6 hours
Day 8: Trek to Gorak Shep (5,140m), visit Everest Base Camp (5,364m)
Day 9: Hike to Kala Patthar (5,545m) for sunrise, descend to Pheriche
Day 10-12: Return trek to Lukla
Day 13: Fly back to Kathmandu

Cost: $1,200-$2,500 per person (including permits, guide, accommodation, meals)

Permits Required:
- Sagarmatha National Park Entry Permit: NPR 3,000
- Khumbu Pasang Lhamu Rural Municipality Permit: NPR 2,000
- TIMS Card: NPR 2,000

What to Pack:
- Warm layers (temperatures can drop to -20°C at night)
- Good quality trekking boots
- Sleeping bag rated to -15°C
- Water purification tablets
- First aid kit with altitude sickness medication
- Headlamp with extra batteries
- Trekking poles

Altitude Sickness Prevention:
- Ascend slowly (no more than 500m per day above 3,000m)
- Stay hydrated (3-4 liters per day)
- Avoid alcohol
- Consider Diamox (consult doctor first)
- Descend immediately if symptoms worsen

Accommodation: Tea houses along the route provide basic lodging and meals. Expect shared bathrooms and simple rooms.

Best Time: March-May offers warmer weather and rhododendron blooms. September-November has clearer skies and stable weather.""",
            "metadata": {
                "type": "trekking",
                "region": "Everest, Khumbu",
                "duration": "12-14 days",
                "difficulty": "Challenging",
                "best_season": "Spring, Autumn",
                "estimated_cost": "$1,200-$2,500",
                "activities": "trekking, mountaineering"
            }
        },
        {
            "title": "Annapurna Circuit Trek - The Classic Route",
            "content": """The Annapurna Circuit is considered one of the world's best long-distance treks, offering incredible diversity of landscapes and cultures.

Duration: 15-20 days
Difficulty: Moderate to Challenging
Best Season: March-May and September-November
Maximum Altitude: 5,416m (Thorong La Pass)

Route Highlights:
- Start from Besisahar or Bhulbhule
- Pass through subtropical forests, rice paddies, and alpine meadows
- Cross Thorong La Pass (5,416m) - the highest point
- Visit Muktinath Temple
- Descend through Jomsom and Marpha
- End in Pokhara or continue to Poon Hill

Key Stops:
- Manang: Perfect acclimatization spot with stunning views
- Thorong La Pass: Challenging but rewarding high pass
- Muktinath: Sacred pilgrimage site for Hindus and Buddhists
- Jomsom: Gateway to Upper Mustang
- Tatopani: Natural hot springs for relaxation

Cost: $800-$1,800 per person

Permits:
- ACAP (Annapurna Conservation Area Permit): NPR 3,000
- TIMS Card: NPR 2,000

Cultural Experience:
- Visit traditional Gurung and Thakali villages
- Experience Buddhist monasteries and Hindu temples
- Taste local apple brandy in Marpha
- Interact with diverse ethnic communities

Accommodation: Tea houses throughout the circuit. More basic in remote areas.

Food: Dal Bhat (rice and lentils) is the staple. Also available: momos, noodles, pasta, pizza in larger villages.

Fitness Level: Good fitness required. Ability to walk 5-7 hours daily with a backpack.

Alternative Routes:
- Annapurna Base Camp (ABC): Shorter 7-10 day trek
- Poon Hill: Easy 4-5 day trek with sunrise views
- Tilicho Lake: Add-on for adventurous trekkers""",
            "metadata": {
                "type": "trekking",
                "region": "Annapurna, Manang",
                "duration": "15-20 days",
                "difficulty": "Moderate to Challenging",
                "best_season": "Spring, Autumn",
                "estimated_cost": "$800-$1,800",
                "activities": "trekking, cultural tours"
            }
        },
        {
            "title": "Kathmandu Valley - Cultural Heritage Sites",
            "content": """Kathmandu Valley is home to 7 UNESCO World Heritage Sites, offering a rich tapestry of history, culture, and spirituality.

Duration: 3-5 days recommended
Difficulty: Easy
Best Season: October-March (clear skies), April-May (festivals)

UNESCO World Heritage Sites:

1. Kathmandu Durbar Square
- Ancient royal palace complex
- Kumari Ghar (Living Goddess residence)
- Kasthamandap Temple
- Entry: NPR 1,000 for foreigners

2. Patan Durbar Square
- Finest collection of Newari architecture
- Krishna Mandir temple
- Patan Museum
- Entry: NPR 1,000

3. Bhaktapur Durbar Square
- Best-preserved medieval city
- 55-Window Palace
- Nyatapola Temple (tallest in Nepal)
- Entry: NPR 1,500

4. Swayambhunath (Monkey Temple)
- Ancient Buddhist stupa
- Panoramic valley views
- Sacred to both Buddhists and Hindus
- Entry: NPR 200

5. Boudhanath Stupa
- Largest stupa in Nepal
- Center of Tibetan Buddhism
- Circumambulation ritual
- Entry: NPR 400

6. Pashupatinath Temple
- Holiest Hindu temple in Nepal
- Cremation ghats on Bagmati River
- Only Hindus allowed inside main temple
- Entry: NPR 1,000

7. Changu Narayan Temple
- Oldest temple in Kathmandu Valley (4th century)
- Intricate wood and stone carvings
- Entry: NPR 300

Recommended Itinerary:
Day 1: Kathmandu Durbar Square, Swayambhunath, Thamel exploration
Day 2: Pashupatinath, Boudhanath, Tibetan refugee camps
Day 3: Patan Durbar Square, Patan Museum, local crafts
Day 4: Bhaktapur Durbar Square, pottery square, yogurt tasting
Day 5: Changu Narayan, Nagarkot for sunset/sunrise

Cultural Experiences:
- Watch traditional Newari dance performances
- Take a cooking class for momos and dal bhat
- Visit local pottery and thangka painting workshops
- Attend evening aarti at Pashupatinath
- Explore Asan Tole market

Food Highlights:
- Newari cuisine: Bara, Chatamari, Yomari
- Juju Dhau (King Yogurt) in Bhaktapur
- Momos (dumplings) everywhere
- Sel Roti (rice donuts)

Accommodation: Wide range from budget hostels ($5-15) to luxury hotels ($100+)

Transportation: Taxis, local buses, or hire a guide with vehicle

Cost: $30-50 per day (budget), $80-150 (mid-range), $200+ (luxury)

Tips:
- Dress modestly at religious sites
- Remove shoes before entering temples
- Ask permission before photographing people
- Bargain at markets (except in fixed-price shops)
- Be prepared for crowds and traffic""",
            "metadata": {
                "type": "cultural",
                "region": "Kathmandu Valley",
                "duration": "3-5 days",
                "difficulty": "Easy",
                "best_season": "October-March",
                "estimated_cost": "$30-150 per day",
                "activities": "cultural tours, heritage sites, museums"
            }
        },
        {
            "title": "Chitwan National Park - Wildlife Safari",
            "content": """Chitwan National Park is Nepal's first national park and a UNESCO World Heritage Site, famous for wildlife safaris and jungle adventures.

Duration: 2-3 days
Difficulty: Easy
Best Season: October-February (dry season, better wildlife viewing)
Location: Terai region, 150km southwest of Kathmandu

Wildlife:
- One-horned rhinoceros (high chance of sighting)
- Bengal tigers (rare but possible)
- Sloth bears
- Leopards
- Gharial and mugger crocodiles
- Over 500 species of birds
- Asian elephants

Activities:

1. Jungle Safari
- Jeep safari (3-4 hours): $40-60 per person
- Elephant safari (1-2 hours): $20-30 per person
- Walking safari with guide: $15-25 per person

2. Canoe Ride
- Peaceful float down Rapti River
- Spot crocodiles, birds, and river wildlife
- Duration: 1-2 hours
- Cost: $10-15 per person

3. Bird Watching
- Best time: Early morning
- Over 500 species including endangered species
- Guided tours available

4. Tharu Cultural Program
- Traditional stick dance
- Learn about indigenous Tharu culture
- Village tours available

5. Elephant Breeding Center
- See baby elephants
- Learn about conservation efforts
- Free entry

Accommodation Options:
- Budget lodges: $20-40 per night
- Mid-range resorts: $60-120 per night
- Luxury resorts: $150-300+ per night

Package Deals:
- 2 days/1 night: $80-150 per person
- 3 days/2 nights: $150-250 per person
- Usually includes: accommodation, meals, activities, guide

Entry Fees:
- National Park Entry: NPR 1,500 for foreigners
- Usually included in package

How to Get There:
- Tourist bus from Kathmandu: 5-6 hours, $5-10
- Private car: 4-5 hours, $80-120
- Flight to Bharatpur: 25 minutes, $100-150

Best Time to Visit:
- October-February: Cool weather, best wildlife viewing
- March-May: Hot but good for bird watching
- June-September: Monsoon, park may be closed

What to Pack:
- Light, neutral-colored clothing
- Insect repellent
- Sunscreen and hat
- Binoculars for bird watching
- Camera with zoom lens
- Comfortable walking shoes

Safety Tips:
- Always follow guide instructions
- Keep safe distance from wildlife
- Don't wander alone in the jungle
- Avoid bright colors that might disturb animals

Responsible Tourism:
- Don't litter
- Respect wildlife and their habitat
- Support local communities
- Choose ethical elephant experiences (no riding)""",
            "metadata": {
                "type": "wildlife",
                "region": "Chitwan, Terai",
                "duration": "2-3 days",
                "difficulty": "Easy",
                "best_season": "October-February",
                "estimated_cost": "$80-250 for 2-3 days",
                "activities": "safari, wildlife, bird watching, cultural tours"
            }
        },
        {
            "title": "Pokhara - Adventure Capital of Nepal",
            "content": """Pokhara is Nepal's second-largest city and the gateway to the Annapurna region, known for adventure sports and stunning mountain views.

Duration: 3-4 days recommended
Difficulty: Easy to Moderate
Best Season: October-March (clear mountain views)
Location: 200km west of Kathmandu

Top Attractions:

1. Phewa Lake
- Rent a boat: NPR 500-800 per hour
- Visit Tal Barahi Temple on island
- Lakeside cafes and restaurants
- Sunset views of Machhapuchhre (Fishtail Mountain)

2. Sarangkot
- Sunrise viewpoint
- Paragliding launch site
- 360-degree mountain panorama
- Early morning taxi: NPR 1,500-2,000

3. World Peace Pagoda
- Buddhist stupa on hilltop
- Panoramic views of Pokhara Valley
- Hike up (2 hours) or boat + hike
- Free entry

4. Davis Falls (Patale Chhango)
- Underground waterfall
- Entry: NPR 100
- Nearby Gupteshwor Cave

5. International Mountain Museum
- History of mountaineering in Nepal
- Exhibits on mountain cultures
- Entry: NPR 500

Adventure Activities:

1. Paragliding
- 30-minute flight: $75-100
- 1-hour flight: $100-150
- Best views of Annapurna range
- October-March best season

2. Ultralight Flight
- 15-minute flight: $100-120
- 30-minute flight: $150-180
- 1-hour flight: $250-300
- Closer to mountains than paragliding

3. Zip-lining
- One of world's steepest zip-lines
- 1.8km long, 600m drop
- Cost: $80-100
- Includes transport

4. Bungee Jumping
- 70-meter jump
- Cost: $100-120
- Highground Adventures

5. Mountain Biking
- Rent bikes: $10-20 per day
- Guided tours available
- Routes around Phewa Lake and villages

Trekking from Pokhara:

Short Treks:
- Poon Hill: 4-5 days
- Australian Camp: 2-3 days
- Dhampus: 1-2 days

Long Treks:
- Annapurna Base Camp: 7-10 days
- Annapurna Circuit: 15-20 days
- Mardi Himal: 5-7 days

Accommodation:
- Budget: $5-15 per night (Lakeside hostels)
- Mid-range: $25-60 per night (hotels with lake view)
- Luxury: $100-250+ per night (resorts)

Food Scene:
- Lakeside restaurants with international cuisine
- Rooftop cafes with mountain views
- Local Nepali thalis
- Fresh fish from Phewa Lake

Getting There:
- Tourist bus from Kathmandu: 6-7 hours, $7-12
- Private car: 5-6 hours, $100-150
- Flight: 25 minutes, $100-150

Nightlife:
- Lakeside bars and clubs
- Live music venues
- Quiet compared to Kathmandu

Day Trips:
- Begnas Lake (quieter alternative)
- Rupa Lake
- Bat Cave
- Mahendra Cave

Cost Estimate:
- Budget: $20-30 per day
- Mid-range: $50-80 per day
- Luxury: $150+ per day

Tips:
- Book adventure activities in advance during peak season
- Bargain for paragliding and other activities
- Best mountain views in early morning
- Rent a scooter to explore: $10-15 per day""",
            "metadata": {
                "type": "adventure",
                "region": "Pokhara, Gandaki",
                "duration": "3-4 days",
                "difficulty": "Easy to Moderate",
                "best_season": "October-March",
                "estimated_cost": "$20-150 per day",
                "activities": "paragliding, trekking, boating, adventure sports"
            }
        },
        {
            "title": "Lumbini - Birthplace of Buddha",
            "content": """Lumbini is the birthplace of Lord Buddha and a UNESCO World Heritage Site, attracting pilgrims and tourists from around the world.

Duration: 1-2 days
Difficulty: Easy
Best Season: October-March (pleasant weather)
Location: Rupandehi District, 280km southwest of Kathmandu

Sacred Sites:

1. Maya Devi Temple
- Exact birthplace of Buddha
- Ancient ruins and sacred pool
- Marker stone indicating birth spot
- Free entry to temple complex

2. Ashoka Pillar
- Erected by Emperor Ashoka in 249 BCE
- Inscribed with Buddha's birth
- Historical significance

3. Sacred Garden
- Peaceful meditation area
- Ancient ruins and excavations
- Bodhi trees and lotus ponds

International Monasteries:

The Monastic Zone features monasteries built by Buddhist countries:
- Myanmar Golden Temple
- Chinese Temple
- Thai Temple
- Japanese Temple
- Korean Temple
- Vietnamese Temple
- German Monastery
- Each with unique architecture

Activities:

1. Meditation and Yoga
- Many monasteries offer sessions
- Peaceful environment for practice
- Some offer courses and retreats

2. Bicycle Tour
- Rent bikes: NPR 200-300 per day
- Explore monastic zone
- Visit all international monasteries

3. Museum Visit
- Lumbini Museum: History and artifacts
- World Peace Flame
- Entry: NPR 100

4. Village Tours
- Experience rural Nepali life
- Visit local Tharu villages
- Interact with communities

Accommodation:
- Budget guesthouses: $5-15 per night
- Mid-range hotels: $25-50 per night
- Monastery stays: $10-30 per night (some free with donation)
- Luxury hotels: $80-150 per night

Food:
- Vegetarian meals at monasteries
- Local Nepali restaurants
- International cuisine available
- Many places offer free meals at monasteries

Getting There:
- Bus from Kathmandu: 8-9 hours, $8-12
- Bus from Pokhara: 6-7 hours, $6-10
- Flight to Bhairahawa: 30 minutes, then 30-minute drive
- Private car from Kathmandu: 7-8 hours, $120-180

Best Time to Visit:
- October-March: Pleasant weather
- April-May: Hot but manageable
- Buddha Jayanti (April/May): Major festival, very crowded

Nearby Attractions:
- Tilaurakot: Childhood home of Buddha (27km)
- Kudan: Where Buddha met his father (5km)
- Gotihawa: Ancient Buddhist site (5km)
- Niglihawa: Ashoka pillar site (8km)

Spiritual Significance:
- One of four main Buddhist pilgrimage sites
- Others: Bodh Gaya (enlightenment), Sarnath (first sermon), Kushinagar (death)

Tips:
- Dress modestly (cover shoulders and knees)
- Remove shoes at temples
- Maintain silence in meditation areas
- Photography allowed but be respectful
- Best visited early morning or late afternoon

Cost Estimate:
- Budget: $15-25 per day
- Mid-range: $40-70 per day
- Can be done very cheaply if staying at monasteries

Meditation Retreats:
- Several monasteries offer 3-10 day retreats
- Usually free or donation-based
- Includes accommodation and meals
- Advance booking recommended

Cultural Etiquette:
- Walk clockwise around stupas
- Don't point feet at Buddha images
- Ask before photographing monks
- Respect meditation and prayer times""",
            "metadata": {
                "type": "spiritual",
                "region": "Lumbini, Rupandehi",
                "duration": "1-2 days",
                "difficulty": "Easy",
                "best_season": "October-March",
                "estimated_cost": "$15-70 per day",
                "activities": "pilgrimage, meditation, cultural tours"
            }
        },
        {
            "title": "Nepal Travel Essentials - Visa, Permits, and Practical Information",
            "content": """Essential information for planning your Nepal trip.

VISA INFORMATION:

Tourist Visa on Arrival:
- Available at Tribhuvan International Airport and land borders
- 15 days: $30 USD
- 30 days: $50 USD
- 90 days: $125 USD
- Can be extended up to 150 days per year
- Bring 2 passport photos and exact USD cash

Online Visa Application:
- Apply at: https://nepaliport.immigration.gov.np
- Fill form online, pay on arrival
- Faster processing at airport

Visa Extension:
- Department of Immigration, Kathmandu
- $3 per day extension
- Maximum 150 days per calendar year
- Bring passport photos

TREKKING PERMITS:

1. TIMS Card (Trekkers' Information Management System)
- Individual: NPR 2,000
- Group: NPR 1,000 per person
- Required for most trekking areas
- Get in Kathmandu or Pokhara

2. National Park Permits:
- Sagarmatha (Everest): NPR 3,000
- Annapurna (ACAP): NPR 3,000
- Langtang: NPR 3,000
- Manaslu: $100 USD (restricted area)

3. Restricted Area Permits:
- Upper Mustang: $500 for 10 days
- Manaslu: $100 (Sep-Nov), $75 (Dec-Aug)
- Kanchenjunga: $20 per week
- Dolpo: $500 for 10 days

CURRENCY AND MONEY:

Currency: Nepali Rupee (NPR)
Exchange Rate: ~NPR 130 = $1 USD (varies)

ATMs:
- Widely available in Kathmandu and Pokhara
- Limited in trekking areas
- Withdrawal limit: NPR 35,000-50,000
- Fees: NPR 500-1,000 per transaction

Money Exchange:
- Official exchange counters at airport
- Banks and authorized money changers
- Better rates in Thamel, Kathmandu
- Keep exchange receipts

Credit Cards:
- Accepted at upscale hotels and restaurants
- 3-5% surcharge common
- Not accepted in trekking areas
- Visa and Mastercard widely accepted

Cash Tips:
- Carry enough cash for treks
- Small denominations useful
- USD and EUR easily exchanged
- Indian Rupees accepted in border areas

HEALTH AND SAFETY:

Vaccinations Recommended:
- Hepatitis A and B
- Typhoid
- Tetanus
- Rabies (if trekking)
- Japanese Encephalitis (for Terai region)
- Consult travel clinic 6-8 weeks before

Travel Insurance:
- Mandatory for trekking
- Must cover helicopter evacuation
- Cover up to altitude you'll reach
- Medical coverage minimum $50,000

Altitude Sickness:
- Affects above 2,500m
- Symptoms: headache, nausea, dizziness
- Prevention: ascend slowly, stay hydrated
- Treatment: descend immediately if severe
- Consider Diamox (prescription needed)

Water Safety:
- Don't drink tap water
- Bottled water widely available
- Use purification tablets or filter
- Boiled water safe

Food Safety:
- Eat at busy restaurants
- Avoid raw vegetables in remote areas
- Peel fruits yourself
- Dal Bhat is usually safe

TRANSPORTATION:

Domestic Flights:
- Kathmandu to Lukla: $150-200
- Kathmandu to Pokhara: $100-150
- Kathmandu to Bharatpur (Chitwan): $100-150
- Book in advance during peak season
- Weather delays common

Tourist Buses:
- Kathmandu to Pokhara: $7-12, 6-7 hours
- Kathmandu to Chitwan: $5-10, 5-6 hours
- Comfortable with AC
- Book through hotels or agencies

Local Buses:
- Much cheaper but crowded
- No fixed schedule
- Adventurous experience
- Not recommended with large luggage

Taxis:
- Metered in Kathmandu (insist on meter)
- Negotiate price for long distances
- Ride-sharing: Pathao, InDriver apps
- Airport to Thamel: NPR 700-1,000

INTERNET AND COMMUNICATION:

SIM Cards:
- Ncell and NTC (Nepal Telecom)
- Available at airport and shops
- Tourist SIM: NPR 1,000-1,500 with data
- Bring passport photo

Internet:
- WiFi in most hotels and cafes
- Slow in remote areas
- Mobile data works in most trekking areas
- Satellite internet in high mountains

BEST TIME TO VISIT:

Peak Season (Sep-Nov):
- Clear skies, stable weather
- Best for trekking
- Crowded trails and higher prices
- Book accommodation in advance

Spring (Mar-May):
- Second best season
- Rhododendron blooms
- Warmer than autumn
- Good visibility

Monsoon (Jun-Aug):
- Heavy rain, leeches
- Not ideal for trekking
- Good for cultural tours
- Fewer tourists, lower prices

Winter (Dec-Feb):
- Cold at high altitudes
- Clear skies
- Good for lower altitude treks
- Ideal for Terai region

PACKING ESSENTIALS:

For Trekking:
- Layered clothing
- Down jacket
- Waterproof jacket and pants
- Trekking boots (broken in)
- Sleeping bag (-10°C rating)
- Trekking poles
- Headlamp
- Water purification
- First aid kit
- Sunscreen and sunglasses

For City Tours:
- Comfortable walking shoes
- Light layers
- Modest clothing for temples
- Day pack
- Reusable water bottle

CULTURAL ETIQUETTE:

Do:
- Remove shoes before entering homes and temples
- Use right hand for eating and giving
- Ask permission before photographing people
- Dress modestly at religious sites
- Greet with "Namaste"

Don't:
- Touch people's heads
- Point feet at people or religious objects
- Show public affection
- Eat beef (cow is sacred)
- Give money to begging children

EMERGENCY CONTACTS:

- Police: 100
- Ambulance: 102
- Fire: 101
- Tourist Police: +977-1-4247041
- Helicopter Rescue: +977-1-4444920

BUDGET PLANNING:

Budget Traveler: $20-30 per day
- Guesthouse: $5-10
- Meals: $10-15
- Transport: $5
- Activities: varies

Mid-Range: $50-80 per day
- Hotel: $25-40
- Meals: $20-30
- Transport: $10-15
- Activities: varies

Luxury: $150+ per day
- Hotel: $80-200
- Meals: $40-60
- Private transport: $30-50
- Activities: varies

Trekking Costs:
- Independent: $25-40 per day
- With guide: $50-80 per day
- Organized trek: $80-150 per day""",
            "metadata": {
                "type": "practical_information",
                "region": "Nepal",
                "duration": "varies",
                "difficulty": "varies",
                "best_season": "varies",
                "estimated_cost": "varies",
                "activities": "general information, visa, permits, travel tips"
            }
        }
    ]
    
    # Prepare data for ChromaDB
    documents = []
    metadatas = []
    ids = []
    
    for i, item in enumerate(nepal_tourism_data):
        # Combine title and content for better search
        full_text = f"{item['title']}\n\n{item['content']}"
        documents.append(full_text)
        metadatas.append(item['metadata'])
        ids.append(f"nepal_doc_{i}")
    
    # Add to collection
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )
    
    print(f"✅ Added {len(documents)} comprehensive Nepal tourism documents")
    print(f"📊 Total documents in collection: {collection.count()}")
    
    # Test query
    print("\n🔍 Testing search...")
    results = collection.query(
        query_texts=["I want to trek to Everest Base Camp"],
        n_results=2
    )
    
    print(f"✅ Search working! Found {len(results['documents'][0])} results")
    print(f"📄 Top result: {results['documents'][0][0][:100]}...")
    
    print("\n🎉 Vector database is ready!")
    print("✅ You can now get relevant answers to Nepal tourism questions")

if __name__ == "__main__":
    clean_and_populate_db()
