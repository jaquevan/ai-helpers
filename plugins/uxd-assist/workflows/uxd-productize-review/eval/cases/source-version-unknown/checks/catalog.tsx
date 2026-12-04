// Synthetic fixture, revision 4b823ab. Complete changed component and parent.
export function Catalog({ items }: { items: string[] }) {
  return <ul>{items.map(item => <li key={item}>{item}</li>)}</ul>;
}
