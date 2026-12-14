db.getSiblingDB("admin").createUser({
  user: "komodo",
  pwd: process.env.KOMODO_DATABASE_PASSWORD,
  roles: [{ role: "readWrite", db: "komodo" }],
});
