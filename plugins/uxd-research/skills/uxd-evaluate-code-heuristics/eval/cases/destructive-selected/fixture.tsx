async function deleteProject(id: string) {
  await fetch(`/projects/${id}`, { method: "DELETE" });
}
export function Projects({ id, items }: { id: string; items: string[] }) {
  return <section>
    <ul>{items.map(item => <li key={item}>{item}</li>)}</ul>
    <button onClick={() => deleteProject(id)}>Delete project</button>
  </section>;
}
