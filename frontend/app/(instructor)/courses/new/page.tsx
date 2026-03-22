"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Card, CardTitle } from "@/components/ui/Card";
import { Input } from "@/components/ui/Input";
import { Button } from "@/components/ui/Button";
import { apiPost } from "@/lib/api";
import { DIFFICULTY_LEVELS } from "@/lib/constants";

export default function NewCoursePage() {
  const router = useRouter();
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("");
  const [difficulty, setDifficulty] = useState("beginner");
  const [hours, setHours] = useState("");
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleCreate = async () => {
    if (!title) { setError("Title is required"); return; }
    setSaving(true);
    setError("");
    try {
      const res = await apiPost<{ data: { id: string } }>("/courses", {
        title, description, category, difficulty,
        estimated_hours: hours ? parseFloat(hours) : undefined,
      });
      router.push(`/instructor/courses/${res.data.id}/edit`);
    } catch (err: any) {
      setError(err.message || "Failed to create course");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="page-title">Create New Course</h1>
      <Card>
        <div className="space-y-4">
          {error && <div className="p-3 bg-red-50 text-error text-sm rounded-lg">{error}</div>}
          <Input label="Course Title" value={title} onChange={(e) => setTitle(e.target.value)} required />
          <div>
            <label className="label">Description</label>
            <textarea className="input-field h-24 py-2" value={description} onChange={(e) => setDescription(e.target.value)} />
          </div>
          <Input label="Category" value={category} onChange={(e) => setCategory(e.target.value)} placeholder="e.g. Web Development" />
          <div>
            <label className="label">Difficulty</label>
            <select className="input-field" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
              {DIFFICULTY_LEVELS.map(d => <option key={d} value={d}>{d.charAt(0).toUpperCase() + d.slice(1)}</option>)}
            </select>
          </div>
          <Input label="Estimated Hours" type="number" value={hours} onChange={(e) => setHours(e.target.value)} />
          <Button onClick={handleCreate} loading={saving}>Create Course</Button>
        </div>
      </Card>
    </div>
  );
}
