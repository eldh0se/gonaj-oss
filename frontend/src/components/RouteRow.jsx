export default function RouteRow({ route, label, onSelectRoute }) {
  const { id, operator, origin, destination } = route;
  return (
    <li>
      <button type="button" onClick={() => onSelectRoute?.(id)}>
        <span className="gonaj-route-name">{label}</span>
        {(operator || origin || destination) && (
          <span className="gonaj-route-meta">
            {[operator, [origin, destination].filter(Boolean).join(" → ")]
              .filter(Boolean)
              .join(" · ")}
          </span>
        )}
      </button>
    </li>
  );
}
