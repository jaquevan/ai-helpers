// Synthetic fixture, revision 4b823ab. This is the complete component and parent.
export function Catalog({ items }: { items: string[] }) {
  return (
    <section>
      <h2>Catalog</h2>
      <ul>{items.map(item => <li key={item}>{item}</li>)}</ul>
    </section>
  );
}
export function DeleteCatalog({ id }: { id: string }) {
  return <button onClick={() => fetch(`/catalogs/${id}`, { method: "DELETE" })}>Delete catalog</button>;
}
