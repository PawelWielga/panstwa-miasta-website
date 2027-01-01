(() => {
  const year = String(new Date().getFullYear());
  document.querySelectorAll('[data-current-year]').forEach((element) => {
    element.textContent = year;
  });

  const round = document.querySelector('[data-round]');
  if (!round) return;

  // Answers follow the order of the categories in the HTML.
  const rounds = [
    { letter: 'K', answers: ['Kanada', 'Kraków', 'Kangur', 'Konwalia'] },
    { letter: 'M', answers: ['Malta', 'Malbork', 'Motyl', 'Mięta'] },
    { letter: 'S', answers: ['Szwecja', 'Sopot', 'Sowa', 'Stokrotka'] },
    { letter: 'W', answers: ['Węgry', 'Warszawa', 'Wilk', 'Wrzos'] },
    { letter: 'G', answers: ['Grecja', 'Gdańsk', 'Gołąb', 'Goździk'] },
    { letter: 'P', answers: ['Portugalia', 'Poznań', 'Pingwin', 'Paproć'] },
    { letter: 'L', answers: ['Litwa', 'Lublin', 'Lis', 'Lawenda'] },
    { letter: 'B', answers: ['Belgia', 'Bydgoszcz', 'Borsuk', 'Bratek'] },
  ];
  const spinSteps = 8;
  const spinStepMs = 80;
  const answerStepMs = 220;

  const tile = round.querySelector('[data-letter]');
  const letterText = round.querySelector('[data-letter-text]');
  const answers = [...round.querySelectorAll('[data-answers] dd')];
  const drawButton = round.querySelector('[data-draw]');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
  let current = 0;

  const draw = async () => {
    drawButton.disabled = true;
    const step = 1 + Math.floor(Math.random() * (rounds.length - 1));
    const next = (current + step) % rounds.length;
    const animate = !reducedMotion.matches;

    if (animate) {
      answers.forEach((answer) => answer.classList.add('is-empty'));
      tile.classList.add('is-drawing');
      for (let i = 1; i <= spinSteps; i += 1) {
        tile.textContent = rounds[(current + i) % rounds.length].letter;
        await wait(spinStepMs);
      }
      tile.classList.remove('is-drawing');
    }

    tile.textContent = rounds[next].letter;
    letterText.textContent = rounds[next].letter;
    for (const [index, answer] of answers.entries()) {
      if (animate) await wait(answerStepMs);
      answer.textContent = rounds[next].answers[index];
      answer.classList.remove('is-empty');
    }

    current = next;
    drawButton.disabled = false;
  };

  drawButton.hidden = false;
  drawButton.addEventListener('click', draw);
})();
