/* Runs before the first paint: apply the theme the reader chose, else follow the system. */
try {
  const saved = localStorage.getItem('theme')
  if (saved) document.documentElement.dataset.theme = saved
} catch { /* storage refused: follow the system */ }
document.documentElement.classList.add('js')
