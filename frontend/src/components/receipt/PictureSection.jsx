// The picture, with a note that the server deletes it once the expense is saved (so there is no delete button).
import { useState } from 'react';
import ReceiptPicture from './ReceiptPicture.jsx';

// Statuses where the server refuses to delete the picture.
const BUSY = ['uploaded', 'reading'];

export const canDeletePicture = ({ receipt, myId, isAdmin }) =>
  Boolean(receipt) && !BUSY.includes(receipt.status) && (receipt.uploader === myId || Boolean(isAdmin));

//   receipt   { id, store, uploader, status }
//   myId      the signed-in person
//   isAdmin   true when they are an admin of the receipt's group
//   load, remove  the picture fetch and delete calls (tests and the preview page pass their own)
export default function PictureSection({ receipt, load }) {
  const [phase, setPhase] = useState('loading');
  return (
    <div className="pic-section">
      <ReceiptPicture receiptId={receipt.id} store={receipt.store} load={load} onPhase={setPhase} />
      {(phase === 'image' || phase === 'pdf') && (
        <p className="sm-mute mb-0">This picture is deleted after you save the expense. The items are kept.</p>
      )}
    </div>
  );
}
