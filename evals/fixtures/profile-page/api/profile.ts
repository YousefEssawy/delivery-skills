export interface Profile { id: string; name: string; createdAt: string }
export const saveProfile = (db: Db, p: Profile) => db.query("UPDATE profiles SET name = $1 WHERE id = $2", [p.name, p.id]);
