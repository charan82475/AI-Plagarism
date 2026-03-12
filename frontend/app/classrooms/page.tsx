import { AuthGuard } from "@/components/auth-guard";
import { ClassroomAccessNotice } from "@/components/classroom-access-notice";
import { ClassroomPanel } from "@/components/classroom-panel";


export default function ClassroomsPage() {
  return (
    <AuthGuard>
      <section className="space-y-8">
        <div className="max-w-3xl space-y-4">
          <p className="text-sm uppercase tracking-[0.2em] text-ink/50">Educator Tools</p>
          <h1 className="font-display text-5xl text-ink">Run classroom-level similarity checks across submissions.</h1>
          <p className="text-lg leading-8 text-ink/75">
            Create classrooms, group assignments, attach student submissions, and flag high-overlap
            pairs from the same dashboard.
          </p>
        </div>
        <ClassroomAccessNotice>
          <ClassroomPanel />
        </ClassroomAccessNotice>
      </section>
    </AuthGuard>
  );
}
