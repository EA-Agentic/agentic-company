/** Inbox links are exact revision selectors, not approval of a newer record. */
export function reviewRevisionMatches(kind:string, revision:string|number|null|undefined) {
  const query=new URLSearchParams(window.location.search);
  const selectors = query.getAll('review');
  if (!selectors.includes(kind)) return true;
  if (selectors.length !== 1 || query.getAll('revision').length !== 1 || !query.get('revision')) return false;
  return revision!=null && query.get('revision')===String(revision);
}

export default function ReviewRevision({kind,revision}:{kind:string;revision:string|number|null|undefined}) {
  if(reviewRevisionMatches(kind,revision))return null;
  const url=new URL(window.location.href);
  url.searchParams.set('review', kind);
  if(revision!=null)url.searchParams.set('revision',String(revision));
  return <p role="alert" className="review-revision-notice">
    <strong>Review updated version.</strong> The inbox revision is missing, ambiguous or no longer current. This link cannot approve the changed record.
    {revision!=null&&<> <a href={url.pathname+url.search+url.hash}>Open current version for a new decision</a></>}
  </p>;
}
