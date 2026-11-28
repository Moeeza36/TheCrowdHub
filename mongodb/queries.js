use("crowd_hub");

print("\nQuery 1 - Student Events");

printjson(db.event_content.find(
    { tags: "Students" },
    { _id: 0, eventId: 1, title: 1, tags: 1 }
).toArray());


print("\nQuery 2 - Events Featuring Aiko Tanaka");

printjson(db.event_content.find(
    { "speakers.name": "Aiko Tanaka" },
    { _id: 0, title: 1, speakers: 1 }
).toArray());


print("\nQuery 3 - Highly Rated Events");

printjson(db.event_content.find(
    { "reviews.rating": { $gt: 4 } },
    { _id: 0, title: 1, reviews: 1 }
).toArray());


print("\nQuery 4 - Character Design Speaker");

printjson(db.event_content.find(
    {
        speakers: {
            $elemMatch: {
                name: "Aiko Tanaka",
                topics: "Character Design"
            }
        }
    },
    { _id: 0, title: 1, speakers: 1 }
).toArray());


print("\nQuery 5 - Indie Music Events");

printjson(db.event_content.find(
    { genres: "Indie" },
    { _id: 0, title: 1, genres: 1 }
).toArray());


print("\nQuery 6 - Gaming or Anime Events");

printjson(db.event_content.find(
    {
        $or: [
            { tags: "Gaming" },
            { tags: "Anime" }
        ]
    },
    { _id: 0, title: 1, tags: 1 }
).toArray());


print("\nQuery 7 - Career Workshops");

printjson(db.event_content.find(
    {
        $and: [
            { tags: "Career" },
            { durationMinutes: { $gte: 60 } }
        ]
    },
    { _id: 0, title: 1, durationMinutes: 1, instructor: 1 }
).toArray());


print("\nQuery 8 - Handmade Craft Vendors");

printjson(db.event_content.find(
    {
        vendors: {
            $elemMatch: {
                products: "Handmade Crafts"
            }
        }
    },
    { _id: 0, title: 1, vendors: 1 }
).toArray());

print("\nUpdate - Night Market Activity");

printjson(db.event_content.updateOne(
    { eventId: 106 },
    { $addToSet: { activities: "Lantern Decorating" } }
));

printjson(db.event_content.findOne(
    { eventId: 106 },
    { _id: 0, title: 1, activities: 1 }
));

print("\nDelete - Temporary Event");

db.event_content.insertOne({
    eventId: 999,
    title: "Cancelled Test Event",
    tags: ["Temporary"]
});

print("Documents before deletion: " +
    db.event_content.countDocuments());

printjson(db.event_content.deleteOne(
    { eventId: 999 }
));

print("Documents after deletion: " +
    db.event_content.countDocuments());

print("\nMongoDB Indexes");

printjson(db.event_content.getIndexes());