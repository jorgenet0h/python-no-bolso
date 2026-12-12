/** Mascote: uma cobrinha simpática saindo do bolso. SVG próprio, sem dependência. */
export default function Cobra({ tamanho = 44 }: { tamanho?: number }) {
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 64 64" role="img" aria-label="Mascote cobrinha">
      <path d="M12 34c0-9 7-14 15-14h6c5 0 8-3 8-7s-3-6-6-6" fill="none" stroke="#2fb25a" strokeWidth="10" strokeLinecap="round" />
      <circle cx="41" cy="9" r="8" fill="#2fb25a" />
      <circle cx="39" cy="8" r="2.4" fill="#fff" /><circle cx="45" cy="8" r="2.4" fill="#fff" />
      <circle cx="39.5" cy="8.3" r="1.2" fill="#2b3a2e" /><circle cx="45.5" cy="8.3" r="1.2" fill="#2b3a2e" />
      <path d="M38 12.5q3 2.5 6 0" fill="none" stroke="#2b3a2e" strokeWidth="1.4" strokeLinecap="round" />
      <path d="M8 32h48v22a6 6 0 0 1-6 6H14a6 6 0 0 1-6-6z" fill="#3b82f6" />
      <path d="M8 32h48v7H8z" fill="#2563c4" />
      <path d="M22 46h20" stroke="#ffc933" strokeWidth="3" strokeLinecap="round" />
    </svg>
  );
}
