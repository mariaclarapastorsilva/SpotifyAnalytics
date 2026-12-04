// Consultas de evidência da Parte 1 no MongoDB.
// Uso: mongosh spotify_nosql --quiet consultas_mongodb.js

print("spotify_nosql> show collections");
db.getCollectionNames().forEach((c) => print(c));

print("\nspotify_nosql> db.top100_songs.countDocuments()");
print(db.top100_songs.countDocuments());

print("\nspotify_nosql> db.top100_songs.find().sort({ rank: 1 }).limit(1)");
printjson(db.top100_songs.find().sort({ rank: 1 }).limit(1).toArray());
