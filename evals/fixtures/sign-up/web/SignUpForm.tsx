export function SignUpForm() {
  const { register, handleSubmit } = useForm();
  return (
    <form onSubmit={handleSubmit(signUp)}>
      <input {...register("email", { required: true })} />
      <input type="password" {...register("password", { required: true, minLength: 6 })} />
      <input {...register("phone", { pattern: /^01[0125][0-9]{8}$/ })} />
      <input {...register("referralCode")} placeholder="Referral code (optional)" />
      <button>Sign up</button>
    </form>
  );
}
