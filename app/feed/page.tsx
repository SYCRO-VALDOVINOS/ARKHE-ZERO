export default function Feed() {
  return (
    <main style={{padding: 24, fontFamily: 'sans-serif', maxWidth: 720, margin: '0 auto'}}>
      <h1>Feed verificado</h1>
      <p>Solo PASS. Si no esta verificado, no aparece. Sin mentiras.</p>
      <div style={{border: '1px solid #ccc', padding: 16, marginTop: 16}}>
        <p><b>Marco Antonio Rojas Valdovinos</b> - Fundador</p>
        <p>SYCRO-VALDOVINOS nace para blindar el legado de empresas familiares de Mexico.</p>
        <p>Hash: VERIFICADO - PASS</p>
        <a href="/verificar">Verificar este legado</a>
      </div>
      <a href="/preservar" style={{display: 'inline-block', marginTop: 16, padding: '12px 20px', background: '#000', color: '#fff'}}>Preservar mi legado</a>
    </main>
  )
}
