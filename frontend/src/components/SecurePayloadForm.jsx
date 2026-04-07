import { useMemo, useState } from 'react'
import { getPublicKey, postSecurePayload } from '../services/api'
import { encryptInWorker } from '../services/encryptionWorkerClient'

const initialState = {
  partnerId: 'partner-demo',
  name: '',
  aadhaarNumber: '',
  deviceId: ''
}

export default function SecurePayloadForm() {
  const [form, setForm] = useState(initialState)
  const [phase, setPhase] = useState('idle')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  const isValid = useMemo(() => {
    return form.partnerId.trim() && form.name.trim() && /^\d{12}$/.test(form.aadhaarNumber) && form.deviceId.trim()
  }, [form])

  function updateField(event) {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setError('')
    setResult(null)
    setPhase('fetching-key')

    try {
      const keyResponse = await getPublicKey()
      setPhase('encrypting')

      const encryptedData = await encryptInWorker(keyResponse.public_key_pem, {
        name: form.name.trim(),
        aadhaar_number: form.aadhaarNumber.trim(),
        device_id: form.deviceId.trim()
      })

      setPhase('submitting')
      const response = await postSecurePayload({
        partner_id: form.partnerId.trim(),
        encrypted_data: encryptedData
      })
      setResult(response)
      setPhase('done')
    } catch (err) {
      setError(err.message || 'Something went wrong')
      setPhase('error')
    }
  }

  const loadingText = {
    'fetching-key': 'Fetching public key…',
    encrypting: 'Encrypting payload in a worker…',
    submitting: 'Submitting encrypted payload…'
  }[phase]

  return (
    <main className="page">
      <section className="card">
        <div className="eyebrow">UIDAI Sandbox</div>
        <h1>Secure Payload Simulator</h1>
        <p className="subtitle">Frontend encrypts the mock identity payload before it ever reaches the Django backend.</p>

        <form onSubmit={handleSubmit} className="form">
          <label>
            Partner ID
            <input name="partnerId" value={form.partnerId} onChange={updateField} placeholder="partner-demo" />
          </label>
          <label>
            Name
            <input name="name" value={form.name} onChange={updateField} placeholder="Lakshmi" />
          </label>
          <label>
            Mock Aadhaar Number
            <input name="aadhaarNumber" value={form.aadhaarNumber} onChange={updateField} placeholder="123412341234" maxLength={12} />
          </label>
          <label>
            Device ID
            <input name="deviceId" value={form.deviceId} onChange={updateField} placeholder="device-001" />
          </label>

          <button disabled={!isValid || ['fetching-key', 'encrypting', 'submitting'].includes(phase)} type="submit">
            {loadingText || 'Encrypt & Submit'}
          </button>
        </form>

        {loadingText ? <div className="status info">{loadingText}</div> : null}
        {error ? <div className="status error">{error}</div> : null}
        {result ? (
          <div className="status success">
            <strong>Success</strong>
            <div>Transaction ID: {result.transaction_id}</div>
            <div>Event Topic: {result.event_topic}</div>
          </div>
        ) : null}
      </section>
    </main>
  )
}
