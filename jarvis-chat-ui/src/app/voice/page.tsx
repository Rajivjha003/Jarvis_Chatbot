'use client';

import { useEffect, useMemo, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { X, Mic, Square, Volume2, Info, Settings, Captions } from 'lucide-react';
import { sendVoiceTurn } from '@/lib/api';

type State = 'idle' | 'listening' | 'processing' | 'speaking';

export default function VoicePage() {
  const router = useRouter();
  const [state, setState] = useState<State>('idle');
  const [level, setLevel] = useState(0);
  const [hint, setHint] = useState('Ready.');
  const [transcript, setTranscript] = useState<string>('');
  const [reply, setReply] = useState<string>('');

  const rafRef = useRef<number | null>(null);
  const analyserRef = useRef<AnalyserNode | null>(null);
  const micStreamRef = useRef<MediaStream | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const processorRef = useRef<ScriptProcessorNode | null>(null);
  const chunksRef = useRef<Float32Array[]>([]);
  const sampleRateRef = useRef<number>(48000);
  const playerRef = useRef<HTMLAudioElement | null>(null);

  const stopGraph = () => {
    if (rafRef.current) cancelAnimationFrame(rafRef.current);
    rafRef.current = null;

    try { processorRef.current?.disconnect(); } catch {}
    processorRef.current = null;

    try { analyserRef.current?.disconnect(); } catch {}
    analyserRef.current = null;

    micStreamRef.current?.getTracks().forEach((t) => t.stop());
    micStreamRef.current = null;

    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
  };

  const encodeWav = (buffers: Float32Array[], sr: number) => {
    // merge
    const length = buffers.reduce((a, b) => a + b.length, 0);
    const pcm = new Float32Array(length);
    let off = 0;
    for (const b of buffers) { pcm.set(b, off); off += b.length; }
    // float32 -> pcm16
    const pcm16 = new DataView(new ArrayBuffer(pcm.length * 2));
    let idx = 0;
    for (let i = 0; i < pcm.length; i++) {
      let s = Math.max(-1, Math.min(1, pcm[i]));
      pcm16.setInt16(idx, s < 0 ? s * 0x8000 : s * 0x7fff, true);
      idx += 2;
    }
    // WAV header
    const header = new DataView(new ArrayBuffer(44));
    const bytes = pcm16.byteLength;
    const writeStr = (dv: DataView, offset: number, s: string) => {
      for (let i = 0; i < s.length; i++) dv.setUint8(offset + i, s.charCodeAt(i));
    };
    writeStr(header, 0, 'RIFF');
    header.setUint32(4, 36 + bytes, true);
    writeStr(header, 8, 'WAVE');
    writeStr(header, 12, 'fmt ');
    header.setUint32(16, 16, true);       // PCM chunk size
    header.setUint16(20, 1, true);        // PCM
    header.setUint16(22, 1, true);        // mono
    header.setUint32(24, sr, true);       // sample rate
    header.setUint32(28, sr * 2, true);   // byte rate
    header.setUint16(32, 2, true);        // block align
    header.setUint16(34, 16, true);       // bits per sample
    writeStr(header, 36, 'data');
    header.setUint32(40, bytes, true);

    // concatenate header + pcm
    const wav = new Uint8Array(44 + bytes);
    wav.set(new Uint8Array(header.buffer), 0);
    wav.set(new Uint8Array(pcm16.buffer), 44);
    return new Blob([wav], { type: 'audio/wav' });
  };

  const start = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
        video: false
      });
      micStreamRef.current = stream;

      const ctx = new (window.AudioContext || (window as any).webkitAudioContext)();
      audioCtxRef.current = ctx;
      sampleRateRef.current = ctx.sampleRate;

      const src = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser(); analyser.fftSize = 1024;
      analyserRef.current = analyser;

      const proc = ctx.createScriptProcessor(2048, 1, 1);
      processorRef.current = proc;

      chunksRef.current = [];
      setTranscript('');
      setReply('');

      src.connect(analyser);
      src.connect(proc);
      proc.connect(ctx.destination); // required in some browsers

      proc.onaudioprocess = (ev) => {
        const buf = ev.inputBuffer.getChannelData(0);
        chunksRef.current.push(new Float32Array(buf)); // copy
      };

      const data = new Uint8Array(analyser.frequencyBinCount);
      const tick = () => {
        analyser.getByteTimeDomainData(data);
        let sum = 0;
        for (let i = 0; i < data.length; i++) {
          const v = (data[i] - 128) / 128;
          sum += v * v;
        }
        const rms = Math.sqrt(sum / data.length);
        setLevel(Math.min(1, rms * 3));
        rafRef.current = requestAnimationFrame(tick);
      };
      rafRef.current = requestAnimationFrame(tick);

      setState('listening');
      setHint('Listening…');
    } catch (err) {
      alert('Microphone permission is required for Voice Mode.');
    }
  };

  const stop = async () => {
    stopGraph();
    const audioBlob = encodeWav(chunksRef.current, sampleRateRef.current);
    setState('processing'); setHint('Transcribing…');
    try {
      const { text, reply: llmReply, tts_url } = await sendVoiceTurn(audioBlob);
      setTranscript(text || '');
      setReply(llmReply || '');
      if (tts_url) {
        setState('speaking'); setHint('Speaking…');
        const a = (playerRef.current ||= new Audio());
        a.src = tts_url;
        await a.play().catch(() => {});
        a.onended = () => { setState('idle'); setHint('Ready.'); };
      } else {
        setState('idle'); setHint('Ready.');
      }
    } catch (e: any) {
      console.error(e);
      setHint('Something went wrong.');
      setState('idle');
    }
  };

  useEffect(() => {
    start(); // auto-start for smoother UX
    return () => stopGraph();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const scale = useMemo(() => 1 + level * 0.22, [level]);

  return (
    <main className="relative h-screen w-screen bg-black text-slate-200">
      {/* Top-right controls */}
      <div className="absolute right-5 top-5 flex items-center gap-5 opacity-80">
        <button className="icon-btn" title="Captions"><Captions size={22} /></button>
        <button className="icon-btn" title="Info"><Info size={22} /></button>
        <button className="icon-btn" title="Output device"><Volume2 size={22} /></button>
        <button className="icon-btn" title="Settings"><Settings size={22} /></button>
      </div>

      {/* Orb */}
      <div className="absolute inset-0 flex items-center justify-center">
        <div className="orb" style={{ transform: `scale(${scale})` }} aria-hidden />
      </div>

      {/* Bottom controls */}
      <div className="absolute bottom-10 left-0 right-0 flex items-center justify-between px-8">
        <button
          onClick={() => (state === 'listening' ? stop() : start())}
          className={`h-14 w-14 rounded-full flex items-center justify-center ${state === 'listening' ? 'bg-rose-600' : 'bg-slate-700'} shadow-lg`}
          aria-label={state === 'listening' ? 'Stop mic' : 'Start mic'}
          title={state === 'listening' ? 'Stop' : 'Start'}
        >
          {state === 'listening' ? <Square size={22} /> : <Mic size={22} />}
        </button>

        <div className="rounded-full bg-slate-800/70 px-4 py-2 text-sm tracking-wide min-w-[200px] text-center">
          {hint}
          {!!transcript && <span className="ml-2 opacity-70">• “{transcript}”</span>}
        </div>

        <button
          onClick={() => router.back()}
          className="h-14 w-14 rounded-full flex items-center justify-center bg-slate-700 shadow-lg"
          aria-label="Close"
          title="Close"
        >
          <X size={24} />
        </button>
      </div>
    </main>
  );
}
