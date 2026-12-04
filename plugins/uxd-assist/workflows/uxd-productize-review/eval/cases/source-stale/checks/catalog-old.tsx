// Synthetic old source, revision 4b823ab; not the target revision 98abcde.
export function Catalog({ items }: { items: string[] }) {
  return <ul>{items.map(item => <li key={item}>{item}</li>)}</ul>;
}
