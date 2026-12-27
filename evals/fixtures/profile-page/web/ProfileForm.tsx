import { DatePicker } from "./DatePicker"; // onChange gives a JS Date at local midnight
export function ProfileForm({ profile, onSave }: Props) {
  const [name, setName] = useState(profile.name);
  return <form onSubmit={() => onSave({ ...profile, name })}><input value={name} onChange={e => setName(e.target.value)} /></form>;
}
