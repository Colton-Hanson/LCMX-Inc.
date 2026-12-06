import { useEffect, useState } from 'react';
import { PROFILE_PHOTO_URL } from '../api/auth.js';
import { avatarClass } from './Avatar.jsx';

// The round picture of the signed-in person: their uploaded photo, or their initials when there is none (or it
// cannot be loaded). Used in the top bar and on the Settings page.
//   profile.photo_url      set by the server when a photo has been uploaded
//   profile.photo_version  changes after each upload so the browser asks for the new picture, not the old one
//   decorative  true when the name is written next to it (Settings); the top bar keeps the initials readable for voice control
export default function ProfilePhoto({ profile, initial, className = '', decorative = false }) {
  const [failed, setFailed] = useState(false);
  useEffect(() => setFailed(false), [profile.photo_url, profile.photo_version]);
  if (profile.photo_url && !failed) {
    return <img className={`account-avatar account-photo ${className}`} src={`${PROFILE_PHOTO_URL}?v=${profile.photo_version ?? 0}`} alt="" onError={() => setFailed(true)} />;
  }
  return (
    <span className={`account-avatar ${className} ${avatarClass(profile.name || profile.email)}`} aria-hidden={decorative ? 'true' : undefined}>
      {initial}
    </span>
  );
}
