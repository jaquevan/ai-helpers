// Synthetic fixture, revision 991a2cd. This is the full handler and parent.
async function deleteProject(id: string) {
  await fetch(`/api/projects/${id}`, { method: "DELETE" });
}
export function ProjectSettings({ id }: { id: string }) {
  return <button onClick={() => deleteProject(id)}>Delete project</button>;
}
export function ProjectList({ projects }: { projects: string[] }) {
  return <ul>{projects.map(project => <li key={project}>{project}</li>)}</ul>;
}
