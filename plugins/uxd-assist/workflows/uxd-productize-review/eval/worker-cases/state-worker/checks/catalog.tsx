type Props = { loading: boolean; error: boolean; items: string[] };

// Complete synthetic parent and changed component at revision 4b823ab.
export function Catalog({ loading, error, items }: Props) {
  if (loading) return <p>Loading results</p>;
  if (error) return <p>Results unavailable</p>;
  return <ul>{items.map((item) => <li key={item}>{item}</li>)}</ul>;
}
