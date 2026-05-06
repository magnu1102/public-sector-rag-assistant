/**
 * Renders a clickable [n] citation marker that scrolls to the matching
 * source card and briefly flashes its background. The card is identified
 * by the DOM id `source-{n}` set by SourceCard.
 */
export default function CitationLink({ n }: { n: number }) {
  const onClick = (e: React.MouseEvent) => {
    e.preventDefault();
    const el = document.getElementById(`source-${n}`);
    if (!el) return;
    el.scrollIntoView({ behavior: "smooth", block: "center" });
    el.classList.remove("citation-flash");
    // Force reflow so the animation restarts on repeat clicks.
    void el.offsetWidth;
    el.classList.add("citation-flash");
  };

  return (
    <a
      href={`#source-${n}`}
      onClick={onClick}
      className="mx-0.5 inline-flex items-center rounded bg-sky-100 px-1.5 text-xs font-medium text-sky-800 hover:bg-sky-200"
      aria-label={`Jump to source ${n}`}
    >
      [{n}]
    </a>
  );
}
