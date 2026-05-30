import ChatPanel from "./components/ChatPanel";
import UploadSidebar from "./components/UploadSidebar";

export default function App() {
  return (
    <div className="flex min-h-screen">
      <UploadSidebar />
      <ChatPanel />
    </div>
  );
}
