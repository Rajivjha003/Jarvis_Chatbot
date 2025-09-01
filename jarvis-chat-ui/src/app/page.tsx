import dynamic from 'next/dynamic';

// prevent “window is not defined” SSR issues
const ChatWindow = dynamic(() => import('@/components/ChatWindow'), {
  ssr: false
});

export default function Page() {
  return <ChatWindow />;
}
