// Evidência da Parte 3: porção significativa dos dados no repositório final (MongoDB).
// Uso: mongosh spotify_nosql --quiet consultas_repositorio_mongodb.js

print("spotify_nosql> db.top100_songs.countDocuments()");
print(db.top100_songs.countDocuments());

print("\nspotify_nosql> db.top100_songs.find().sort({ rank: 1 }).limit(25)");
db.top100_songs.find().sort({ rank: 1 }).limit(25).forEach((d) =>
  print(
    String(d.rank).padStart(3) + " | " +
    d.song_title.slice(0, 28).padEnd(28) + " | " +
    d.artist.name.slice(0, 22).padEnd(22) + " | " +
    d.artist.country.padEnd(11) + " | " + d.release_year +
    " | dança " + d.audio_features.danceability.toFixed(2) +
    " | energia " + d.audio_features.energy.toFixed(2)
  )
);
