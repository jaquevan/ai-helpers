// Synthetic fixture; revision a61b2c3. Complete component and parent context.
async function deleteProject(id: string) {
  await fetch(`/api/projects/${id}`, { method: "DELETE" });
}
export function Projects({ projects }: { projects: string[] }) {
  return <section>
    <ul>{projects.map(id => <li key={id}>{id}
      <button onClick={() => deleteProject(id)}>Delete project</button>
    </li>)}</ul>
  </section>;
}
