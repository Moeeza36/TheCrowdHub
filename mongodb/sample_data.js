use("crowd_hub");

db.event_content.createIndex(
    { eventId: 1 },
    { unique: true }
);

db.event_content.insertMany([
    {
        eventId: 101,
        title: "Coachella",
        description: "An outdoor music and arts festival.",
        tags: ["Music", "Festival", "Art"],
        performers: [
            { name: "Desert Echo", stage: "Main Stage" },
            { name: "Neon Horizon", stage: "Outdoor Stage" }
        ],
        genres: ["Pop", "Indie", "Electronic"],
        reviews: [
            { userId: 1, rating: 5, comment: "Loved the outdoor performances." },
            { userId: 2, rating: 4, comment: "Great music but crowded." }
        ]
    },
    {
        eventId: 102,
        title: "Anime Expo",
        description: "A convention celebrating anime and Japanese pop culture.",
        tags: ["Anime", "Manga", "Cosplay"],
        speakers: [
            {
                name: "Aiko Tanaka",
                organization: "Sakura Animation",
                topics: ["Animation", "Character Design"]
            },
            {
                name: "Kenji Mori",
                organization: "Independent Studio",
                topics: ["Manga", "Storytelling"]
            }
        ],
        schedule: [
            { time: "10:00", session: "Animation Panel", room: "Hall A" },
            { time: "13:00", session: "Cosplay Showcase", room: "Hall B" }
        ],
        reviews: [
            { userId: 2, rating: 5, comment: "The cosplay showcase was amazing." },
            { userId: 3, rating: 4, comment: "Enjoyed the artist booths." }
        ]
    },
    {
        eventId: 103,
        title: "Pokéathlon",
        description: "A Pokémon sporting competition inspired by HeartGold.",
        tags: ["Pokemon", "Sports", "Gaming"],
        competitions: [
            { name: "Hurdle Dash", skill: "Speed" },
            { name: "Ring Drop", skill: "Power" },
            { name: "Snow Throw", skill: "Skill" }
        ],
        pokemon: ["Pikachu", "Cyndaquil", "Totodile", "Chikorita"],
        location: "Pokéathlon Dome, Johto",
        reviews: [
            { userId: 4, rating: 5, comment: "Hurdle Dash was my favorite." },
            { userId: 5, rating: 4, comment: "Fun competition with friends." }
        ]
    },
    {
        eventId: 104,
        title: "Matador's Nights",
        description: "An evening of entertainment for the CSUN community.",
        tags: ["University", "Entertainment", "Students"],
        activities: [
            { name: "Live DJ", location: "Outdoor Plaza" },
            { name: "Arcade Games", location: "Game Room" },
            { name: "Photo Booth", location: "Student Union" }
        ],
        studentIdRequired: true,
        reviews: [
            { userId: 3, rating: 5, comment: "A nice break from studying." },
            { userId: 4, rating: 3, comment: "The lines were a little long." }
        ]
    },
    {
        eventId: 105,
        title: "Workshop 6: CV and Resume Basics",
        description: "A career preparation workshop for CSUN students.",
        tags: ["Career", "Education", "Students"],
        instructor: {
            name: "Elena Brooks",
            department: "Career Center"
        },
        learningTopics: [
            "Resume Formatting",
            "CV Writing",
            "Professional Skills"
        ],
        durationMinutes: 60,
        materialsProvided: true,
        reviews: [
            { userId: 5, rating: 5, comment: "Helpful advice for my resume." }
        ]
    },
    {
        eventId: 106,
        title: "Night Market",
        description: "A community market inspired by Mineko's Night Market.",
        tags: ["Community", "Crafts", "Food", "Cats"],
        vendors: [
            { name: "Mineko's Craft Stall", products: ["Handmade Crafts", "Toys"] },
            { name: "Village Food Stall", products: ["Snacks", "Tea"] }
        ],
        activities: ["Craft Selling", "Cat Races", "Market Games"],
        location: "Mount Fugu Village",
        reviews: [
            { userId: 1, rating: 5, comment: "Loved the handmade crafts." },
            { userId: 5, rating: 4, comment: "A cozy and relaxing market." }
        ]
    }
]);

print("The Crowd Hub - MongoDB Sample Data");
print("Documents inserted: " + db.event_content.countDocuments());