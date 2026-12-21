export default function Home() {
  return (
    <main style={{padding: 24, fontFamily: 'sans-serif', maxWidth: 720, margin: '0 auto'}}>
      <h1>SYCRO-VALDOVINOS</h1>
      <p><b>No es digitalización, es fundación.</b></p>
      <p>Blindamos el legado de empresas familiares de México con fecha cierta e inmutabilidad criptográfica.</p>
      <h2>En 3 pasos, corazón, sin mentiras:</h2>
      <p>1. Preservas tu memoria, acta, foto, historia - Tú la firmas, 51% humano.</p>
      <p>2. Te damos hash + firma + fecha - Nadie la puede cambiar sin que se note.</p>
      <p>3. Cualquiera la puede verificar en /verificar - Sin tener que creernos.</p>
      <a href="/verificar" style={{display: 'inline-block', padding: '12px 20px', background: '#000', color: '#fff', marginRight: 12}}>Verificar legado</a>
      <a href="/feed" style={{display: 'inline-block', padding: '12px 20px', border: '1px solid #000'}}>Ver feed verificado</a>
      <h2 style={{marginTop: 32}}>¿Eres empresa familiar?</h2>
      <p>Escríbenos: marco.a.rojas.v@hotmail.com</p>
      <p>Asunto: QUIERO BLINDAR MI LEGADO</p>
      <p>Fundador: Marco Antonio Rojas Valdovinos</p>
    </main>
  )
}
