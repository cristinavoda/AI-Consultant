
import { useEffect, useState } from 'react';
import './BrandLogo.css';

const phrases = ['Asistente IA', 'Consultor IA'];

interface BrandLogoProps {
  animated?: boolean;
  speed?: number;
}

function BrandLogo({
  animated = true,
  speed = 110,
}: BrandLogoProps) {
  const [phraseIndex, setPhraseIndex] = useState(0);
  const [displayedText, setDisplayedText] = useState('');
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (!animated) {
      setDisplayedText(phrases[0]);
      return;
    }

    const currentPhrase = phrases[phraseIndex];

    let delay = deleting ? 55 : speed;

    if (!deleting && displayedText === currentPhrase) {
      delay = 1800;
    }

    if (deleting && displayedText === '') {
      delay = 400;
    }

    const timer = window.setTimeout(() => {
      if (!deleting && displayedText === currentPhrase) {
        setDeleting(true);
        return;
      }

      if (deleting && displayedText === '') {
        setDeleting(false);
        setPhraseIndex((previous) =>
          (previous + 1) % phrases.length
        );
        return;
      }

      setDisplayedText(
        deleting
          ? currentPhrase.slice(0, displayedText.length - 1)
          : currentPhrase.slice(0, displayedText.length + 1)
      );
    }, delay);

    return () => window.clearTimeout(timer);
  }, [displayedText, deleting, phraseIndex, animated, speed]);

  return (
    <div className="brand-logo" aria-label="AI Consultant">
      <svg
        className="brand-logo__bubble"
        viewBox="0 0 340 145"
        role="img"
        aria-label="Globo de conversación AI Consultant"
      >
        <path
          className="brand-logo__outline"
          d="M22 22 Q22 10 36 10 H304 Q318 10 318 24 V101 Q318 115 304 115 H100 L65 139 V115 H36 Q22 115 22 101 Z"
        />

        <text
          className="brand-logo__text"
          x="170"
          y="75"
          textAnchor="middle"
        >
          {displayedText}
        </text>
      </svg>

      <span className="brand-logo__cursor" aria-hidden="true" />
    </div>
  );
}

export default BrandLogo;
