export function Projects({ items, remove }: { items: string[]; remove: () => void }) {
  return <section>
    <ul>{items.map(item => <li key={item}>{item}</li>)}</ul>
    <button onClick={remove}>Delete all projects</button>
  </section>;
}
