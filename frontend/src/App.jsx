import SchedulingShell, { Progress, SchedulingPanel } from './components/SchedulingShell.jsx';

const steps = ['Visit details', 'Choose a time', 'Review'];

export default function App({ clinicPhone }) {
  return (
    <SchedulingShell
      clinicTitle="Clinic Online Scheduling"
      clinicPhone={clinicPhone}
      heroDescription={(
        <>
          To book an appointment, <a href="#scheduling-help">get help from our scheduling team</a>.
        </>
      )}
    >
      <Progress steps={steps} currentStep={0} />
      <SchedulingPanel title="Visit details">
        <p>
          Online booking isn’t available yet. See the help area for ways to contact the clinic.
        </p>
      </SchedulingPanel>
    </SchedulingShell>
  );
}
