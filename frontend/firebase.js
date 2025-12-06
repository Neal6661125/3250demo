// ----------------------------
// Firebase Cloud Initialization
// ----------------------------
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js";
import { getFirestore, collection, addDoc, getDocs, deleteDoc, doc }
    from "https://www.gstatic.com/firebasejs/10.7.1/firebase-firestore.js";

const firebaseConfig = {
  apiKey: "AIzaSyDlM3lSQBgRZ9x_R-bC55VneCq4ya1cOqI",
  authDomain: "scheduler-simulator.firebaseapp.com",
  databaseURL: "https://scheduler-simulator-default-rtdb.asia-southeast1.firebasedatabase.app",
  projectId: "scheduler-simulator",
  storageBucket: "scheduler-simulator.firebasestorage.app",
  messagingSenderId: "1047760456614",
  appId: "1:1047760456614:web:e0c43d146b7cf6aeab1d67",
  measurementId: "G-YDV5PSYSDF"
};

const app = initializeApp(firebaseConfig);
const db = getFirestore(app);

// 导出
window.db = db;
window.addDoc = addDoc;
window.getDocs = getDocs;
window.deleteDoc = deleteDoc;
window.collection = collection;
window.doc = doc;
