import { AlertTriangle, CheckCircle2, PlusCircle } from 'lucide-react';

export default function SkillBadge({ skill, variant = 'neutral' }) {
  if (variant === 'matched') {
    return (
      <span className="badge badge-success">
        <CheckCircle2 size={13} />
        {skill}
      </span>
    );
  }
  if (variant === 'missing') {
    return (
      <span className="badge badge-warning">
        <AlertTriangle size={13} />
        {skill}
      </span>
    );
  }
  if (variant === 'additional') {
    return (
      <span className="badge badge-purple">
        <PlusCircle size={13} />
        {skill}
      </span>
    );
  }
  return <span className="badge badge-neutral">{skill}</span>;
}
