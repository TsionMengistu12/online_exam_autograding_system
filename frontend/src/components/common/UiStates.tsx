import { useEffect, useState } from "react";
import { CheckCircle2, CircleAlert, LoaderCircle, LogOut } from "lucide-react";
import Modal from "./Modal";
import Button from "./Button";
import { clearTokens } from "../../services/authStorage";

export function LoadingState({message="Please wait while we load your information."}:{message?:string}){return <div className="ui-state" role="status"><LoaderCircle className="ui-spinner" size={30}/><h2>Loading data...</h2><p>{message}</p></div>}
export function ErrorState({message="We couldn't load the requested data.",onRetry}:{message?:string;onRetry:()=>void}){return <div className="ui-state ui-error-state" role="alert"><CircleAlert size={30}/><h2>Something went wrong</h2><p>{message}</p><Button onClick={onRetry}>Retry</Button></div>}
export function SuccessToast({message,onClose}:{message:string;onClose:()=>void}){useEffect(()=>{const id=window.setTimeout(onClose,3500);return()=>window.clearTimeout(id)},[onClose]);return <div className="success-toast" role="status"><CheckCircle2 size={19}/><div><strong>Success</strong><p>{message}</p></div><button onClick={onClose} aria-label="Dismiss success message">×</button></div>}
export function ValidationSummary({errors}:{errors:string[]}){if(!errors.length)return null;return <div className="validation-summary" role="alert"><strong>Please correct the following fields:</strong><ul>{errors.map((e,i)=><li key={`${i}-${e}`}>{e}</li>)}</ul></div>}
export function LogoutDialog({open,onCancel}:{open:boolean;onCancel:()=>void}){const [busy,setBusy]=useState(false);return <Modal isOpen={open} title="Log Out" onClose={onCancel}><div className="logout-dialog"><LogOut size={28}/><p>Are you sure you want to log out of ExamFlow?</p><div className="modal-footer"><Button variant="outline" onClick={onCancel}>Cancel</Button><Button variant="danger" loading={busy} onClick={()=>{setBusy(true);clearTokens();sessionStorage.removeItem("session_login");window.location.assign("/login")}}>Yes, Log Out</Button></div></div></Modal>}
